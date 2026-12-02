#!/usr/bin/env node
/**
 * 루트의 정적 웹 파일(PWA)만 골라 www/ 로 복사한다.
 * GitHub Pages 는 루트 구조를 그대로 쓰므로 이 스크립트는 www/ 만 건드린다.
 * node_modules / android / scripts / .git 같은 폴더가 웹 번들에 섞이지 않도록 화이트리스트로 복사한다.
 */
const fs = require("fs");
const path = require("path");

const ROOT = path.resolve(__dirname, "..");
const OUT = path.join(ROOT, "www");

const FILES = ["index.html", "app.js", "styles.css", "manifest.json", "sw.js", "privacypolicy.html"];
const DIRS = ["assets"];
const SKIP_DIR_ENTRIES = new Set(["node_modules", "android", "www", "scripts", ".git", ".github"]);

function clean(dir) {
  if (!fs.existsSync(dir)) return;
  for (const entry of fs.readdirSync(dir)) {
    fs.rmSync(path.join(dir, entry), { recursive: true, force: true });
  }
}

function copyDir(src, dest) {
  fs.mkdirSync(dest, { recursive: true });
  for (const entry of fs.readdirSync(src, { withFileTypes: true })) {
    if (entry.name.startsWith(".")) continue;
    const from = path.join(src, entry.name);
    const to = path.join(dest, entry.name);
    if (entry.isDirectory()) copyDir(from, to);
    else if (entry.isFile()) fs.copyFileSync(from, to);
  }
}

fs.mkdirSync(OUT, { recursive: true });
clean(OUT);

let copied = 0;
for (const file of FILES) {
  const from = path.join(ROOT, file);
  if (!fs.existsSync(from)) {
    console.warn(`[prepare:web] 건너뜀 (없음): ${file}`);
    continue;
  }
  fs.copyFileSync(from, path.join(OUT, file));
  copied += 1;
}
for (const dir of DIRS) {
  const from = path.join(ROOT, dir);
  if (!fs.existsSync(from)) {
    console.warn(`[prepare:web] 건너뜀 (없음): ${dir}/`);
    continue;
  }
  copyDir(from, path.join(OUT, dir));
  copied += 1;
}

// 안전장치: 웹 번들에 개발 폴더가 섞이면 즉시 실패
for (const forbidden of SKIP_DIR_ENTRIES) {
  if (fs.existsSync(path.join(OUT, forbidden))) {
    console.error(`[prepare:web] 실패: www/ 안에 ${forbidden} 가 들어 있습니다.`);
    process.exit(1);
  }
}

console.log(`[prepare:web] 완료 → www/ (${copied}개 항목, 루트 파일 구조는 그대로)`);
