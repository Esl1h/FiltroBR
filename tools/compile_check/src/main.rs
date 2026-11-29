//! Parses every rule of the given lists with adblock-rust, the engine Brave ships, and exits
//! with 1 if it rejects any rule. adblock-rust's list loader skips bad rules silently, so each
//! rule goes through `parse_filter`, which says why a rule fails.
use adblock::lists::{parse_filter, ParseOptions};
use std::{env, fs, process::ExitCode};

fn main() -> ExitCode {
    let paths: Vec<String> = env::args().skip(1).collect();
    if paths.is_empty() {
        eprintln!("usage: compile_check <list>...");
        return ExitCode::from(2);
    }

    let mut rejected = 0;
    for path in &paths {
        let text = match fs::read_to_string(path) {
            Ok(text) => text,
            Err(err) => {
                eprintln!("{path}: {err}");
                return ExitCode::from(2);
            }
        };

        let (mut accepted, mut bad) = (0, 0);
        for (index, line) in text.lines().enumerate() {
            let rule = line.trim();
            let is_header = rule.starts_with('[') && rule.ends_with(']');
            if rule.is_empty() || rule.starts_with('!') || is_header {
                continue;
            }
            match parse_filter(rule, false, ParseOptions::default()) {
                Ok(_) => accepted += 1,
                Err(err) => {
                    bad += 1;
                    eprintln!("{path}:{}: {err}: {rule}", index + 1);
                }
            }
        }
        println!("{path}: {accepted} accepted, {bad} rejected");
        rejected += bad;
    }

    if rejected > 0 {
        ExitCode::FAILURE
    } else {
        ExitCode::SUCCESS
    }
}
