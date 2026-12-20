# Liam redraws (19 Dec 2026)

Upload point for new Liam sheets from Gemini, mirroring the laptop folder
`C:\Users\agnos\Downloads\AF_Liam_Reference_2026-12-19\`.

- `DRAFTS/`: new sheets waiting for Percy's OK.
- `LOCKED/`: sheets Percy has approved. Never overwrite a locked file. Add a new version instead.

To push from the laptop (Git Bash or PowerShell), run once:

    git clone https://github.com/percypot/af-hub.git C:\Users\agnos\af-hub

After each saved sheet:

    cd C:\Users\agnos\af-hub
    git pull
    copy C:\Users\agnos\Downloads\AF_Liam_Reference_2026-12-19\DRAFTS\<file>.jpg files\art\liam-redraws-2026-12-19\DRAFTS\
    git add files/art/liam-redraws-2026-12-19
    git commit -m "Liam draft: <file>"
    git push
