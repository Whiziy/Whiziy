name: Tech Stack Card

on:
  workflow_dispatch:
  push:
    paths:
      - techstack.py

permissions:
  contents: write

jobs:
  generate:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4

      - name: Generate techstack.svg
        run: python3 techstack.py

      - name: Commit
        run: |
          git config user.name "github-actions[bot]"
          git config user.email "github-actions[bot]@users.noreply.github.com"
          git add techstack.svg
          git commit -m "update techstack card" || echo "no changes"
          git pull --rebase origin main
          git push
