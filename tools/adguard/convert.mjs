// Reads a uBlock Origin filter list on stdin, writes it in AdGuard syntax on stdout.
// The converter is syntactic: it does not check that a scriptlet exists.
import { RawFilterListConverter } from '@adguard/agtree/converter';

const chunks = [];
for await (const chunk of process.stdin) {
  chunks.push(chunk);
}

const { result } = RawFilterListConverter.convertToAdg(Buffer.concat(chunks).toString('utf8'));
process.stdout.write(result.endsWith('\n') ? result : `${result}\n`);
