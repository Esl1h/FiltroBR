//! Answers the crawler's questions about the lists given as arguments, with adblock-rust, the
//! engine Brave ships. One request line in, one answer line out, on stdin and stdout:
//!
//!   N<TAB>url<TAB>source_url<TAB>request_type   ->  "1" if the request is blocked, else "0"
//!   C<TAB>url<TAB>classes<TAB>ids               ->  selectors to hide, joined by U+001F
//!
//! `classes` and `ids` are space separated and may be empty. A request it cannot answer gets
//! "E<TAB>reason". Not applied: procedural cosmetic actions (:style, :has-text, ...) and scriptlets.
use adblock::lists::{FilterSet, ParseOptions};
use adblock::request::Request;
use adblock::Engine;
use std::io::{self, BufRead, Write};
use std::{env, fs, process::ExitCode};

fn answer(engine: &Engine, line: &str) -> Result<String, String> {
    let fields: Vec<&str> = line.split('\t').collect();
    match fields.as_slice() {
        ["N", url, source, kind] => {
            let request =
                Request::new(url, source, kind, "GET").map_err(|err| format!("{err}: {url}"))?;
            let blocked = engine.check_network_request(&request).should_block();
            Ok(if blocked { "1" } else { "0" }.to_string())
        }
        ["C", url, classes, ids] => {
            let resources = engine.url_cosmetic_resources(url);
            let mut selectors: Vec<String> = resources.hide_selectors.iter().cloned().collect();
            if !resources.generichide {
                selectors.extend(engine.hidden_class_id_selectors(
                    classes.split_whitespace(),
                    ids.split_whitespace(),
                    &resources.exceptions,
                ));
            }
            selectors.sort();
            Ok(selectors.join("\u{1f}"))
        }
        _ => Err(format!("bad request: {line}")),
    }
}

fn main() -> ExitCode {
    let paths: Vec<String> = env::args().skip(1).collect();
    if paths.is_empty() {
        eprintln!("usage: engine_eval <list>...");
        return ExitCode::from(2);
    }

    let mut set = FilterSet::new(false);
    for path in &paths {
        match fs::read_to_string(path) {
            Ok(text) => {
                set.add_filter_list(text, ParseOptions::default());
            }
            Err(err) => {
                eprintln!("{path}: {err}");
                return ExitCode::from(2);
            }
        }
    }
    let engine = Engine::new_with_filter_set(set);

    let mut out = io::stdout().lock();
    for line in io::stdin().lock().lines() {
        let Ok(line) = line else {
            return ExitCode::from(2);
        };
        let reply = answer(&engine, &line).unwrap_or_else(|reason| format!("E\t{reason}"));
        if writeln!(out, "{reply}").and_then(|()| out.flush()).is_err() {
            return ExitCode::from(2);
        }
    }
    ExitCode::SUCCESS
}
