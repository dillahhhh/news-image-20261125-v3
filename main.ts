// Entry point for the news-image-20261125 v3 submission.
//
// The artwork itself is produced by render.py, which draws the
// 25 November 2026 front page into entry.png next to this file.
// This program only carries that finished image into the output
// directory the runner collects it from.
import { copyFileSync, mkdirSync, statSync } from "node:fs";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const here = dirname(fileURLToPath(import.meta.url));
const source = join(here, "entry.png");
const outDir = "/output";

mkdirSync(outDir, { recursive: true });
copyFileSync(source, join(outDir, "entry.png"));
const bytes = statSync(join(outDir, "entry.png")).size;
console.log(`wrote /output/entry.png (${bytes} bytes)`);
