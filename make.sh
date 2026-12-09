  VER="1.0.4"
  # git tag -d v${VER} && git push origin --delete v${VER}
  git tag -a v${VER} -m "Release LiftOverZ v${VER}"
  git push origin v${VER} --tags
  
  # tree -a -n --gitignore -I .git -o data/codebase.md
  # find README.md *.py requirements.txt tests locales .github/workflows chocolatey -type f ! -name "*.png" | while read -r file; do echo -e "\n### Файл: \`$file\`\n"; echo '```'; cat "$file"; echo ; echo '```'; done >> data/codebase.md
