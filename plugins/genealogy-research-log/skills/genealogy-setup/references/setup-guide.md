# Setup guide — wording and troubleshooting

Use plain language. One step at a time. Product screens change; if a button is not where described, ask the user what they see and search https://support.claude.com for the current steps.

## 1. Claude plan

- Claude has a free plan and paid plans. This plugin needs a paid plan (Pro or Max) because plugins and Claude in Chrome are paid features.
- Pro suits occasional research sessions. Max gives much more usage, which helps with long research sessions on many ancestors.
- Sign up or upgrade at https://claude.ai. Look up current prices on the Claude website rather than quoting them.

## 2. Claude desktop app

- Download from https://claude.ai/download (Mac or Windows) and sign in with the same account.
- The desktop app lets Claude read and save files in a folder on the computer.

## 3. Claude in Chrome

- Install the Claude extension for Google Chrome (find it from the Claude website or the Chrome Web Store; make sure the publisher is Anthropic).
- Pin it to the toolbar and sign in with the same Claude account.
- Claude in Chrome must be approved on each site before Claude can read it. When Claude first acts on a site, the extension asks; the user chooses **"Always allow actions on this site"** for each genealogy site.
- Signs that approval is still pending: the page loads but Claude cannot read it (timeouts, or "blocked by your site permissions"). The user checks the Claude side panel for the prompt, or opens Claude icon → ⋮ → Extension settings → Permissions to see which sites are allowed. There is no "add site" button there; a site appears after the user approves it in the prompt.
- Even on approved sites, Claude still asks before purchases, downloads, deleting data, creating accounts or entering sensitive information.
- Troubleshooting: Chrome must be open; the extension must be signed in; restarting Chrome fixes most connection problems.

## 4. Genealogy sites

Show this whole list as a numbered list in the chat (not a multiple-choice prompt, which shows only 4 options). The user replies with numbers or names and adds any sites that are not listed. Up to 20 sites is fine.

| Site | Home page | Free or paid |
|---|---|---|
| FamilySearch | https://www.familysearch.org | Free account |
| Ancestry | https://www.ancestry.com | Paid (some free indexes) |
| Findmypast | https://www.findmypast.com | Paid |
| MyHeritage | https://www.myheritage.com | Paid |
| Find a Grave | https://www.findagrave.com | Free |
| American Ancestors | https://www.americanancestors.org | Paid membership |
| Geneanet | https://www.geneanet.org | Free / Premium |
| Filae | https://www.filae.com | Paid |
| Storied | https://www.storied.com | Paid |
| Newspaper Archive | https://newspaperarchive.com | Paid |
| GRO (England & Wales) | https://www.gro.gov.uk | Free account |
| FreeBMD | https://www.freebmd.org.uk | Free, no sign-in |
| FreeCEN | https://www.freecen.org.uk | Free, no sign-in |
| FreeREG | https://www.freereg.org.uk | Free, no sign-in |
| ScotlandsPeople | https://www.scotlandspeople.gov.uk | Pay per view (free search) |
| Newspapers.com | https://www.newspapers.com | Paid |
| GenealogyBank | https://www.genealogybank.com | Paid |
| Chronicling America (Library of Congress) | https://www.loc.gov/collections/chronicling-america/ | Free, no sign-in |
| Fold3 | https://www.fold3.com | Paid (some free) |
| BillionGraves | https://billiongraves.com | Free / Plus |
| WikiTree | https://www.wikitree.com | Free |
| Geni | https://www.geni.com | Free / Pro |

Open and check the chosen sites in batches of 3–4, not all at once. For each site: the user signs in, approves it in Claude in Chrome ("Always allow actions on this site"), and Claude reads the page to confirm. A site is ready only when it is both signed in and approved.

The user signs in themselves in Chrome. Claude never sees or types passwords. Sites remember the sign-in for a while; before a research session, the user checks they are still signed in.

Remind the user: they are responsible for following each site's terms of use. Claude reads pages the way they would, one person at a time, at their direction.

## 5. Genealogy folder

- Suggest a folder named `Genealogy` in Documents if they do not have one.
- In the Claude desktop app, they add the folder to the task (the add-folder or folder-access option). Claude can also ask for access.
- Subfolders Claude creates: `Family Research Logs` (one `<Surname> Family` folder per surname, and inside it one folder per person, `<Full Name> <year> <PID>`, holding that person's log, story and a `Superseded` folder of older copies; people who are not ancestors go in `Family Research Logs/XXNot in my line`), `_tools` (the toolkit), `_data` (one data file per log), `Superseded` (tracker and script backups), `_claude_staging` (working copies for the Project).

## 6–7. Toolkit

Files: `refill.py`, `makemd.py`, `extract.py`, `helpers.py`, `folders.py`, `tracker.py`, `make_log.sh`, `story.py`, `Research_Log_Template.docx`, `data_SKELETON.json`.

Updating from an older version of the plugin: copy any new or changed toolkit files into `_tools` (for 0.6.0: the updated `helpers.py`, `refill.py`, `makemd.py`, `tracker.py` and `story.py`, plus a new `researcher.txt`; for 0.5.0: the new `folders.py` and the updated `make_log.sh`, `story.py` and `tracker.py`; for 0.3.0: the new `story.py` and the updated `tracker.py`), telling the user which files are replaced. Their research data and tracker entries are kept. Before replacing scripts, copy the old ones into `Superseded/` as `<name> (<date>, before <version>).<ext>`. Updating to 0.5.0 from an older version: first back up the whole Genealogy folder, then run `python3 _tools/folders.py --organize` (dry run, shows every move) and, once the user approves, `--organize --apply` to move existing logs, stories and Superseded copies into person folders (a list of moves is written to `Organize_Log_<date>.csv`). Superseded copies saved under an older name or year are left in the top-level `Superseded/` — move them by hand into the right person's `Superseded/`. Then run `tracker.py` and give the user the new SAVING section of the Project instructions.

Claude also writes `timezone.txt` with the user's time zone (one IANA name, e.g. `America/Denver`). The scripts use it for the dates in Superseded file names, citation "accessed" dates and the tracker. Without it they use UTC, which can put dates a day off. If the user moves, they change that one line.

Claude also writes `researcher.txt` with the user's name as it appears in FamilySearch. The "Add alert note" Tree Action at the end of each log asks other FamilySearch users to message that name before changing the person; without the file the note says "the contributor of this note".

They need Python 3 with python-docx and openpyxl. LibreOffice (free) makes the PDFs; without it, Claude makes the PDF in its own workspace.

## 8. Claude Project

- In Claude, create a Project (e.g. "Family Search"). Use a **classic Project**: if a **Project coordinator** switch appears after clicking **New project**, leave it off. In a classic Project each ancestor's chat is listed under the Project in the sidebar. The new (beta) Projects run as one conversation with threads inside it, so ancestors are not listed one by one. If the user's account only offers the new version, the plugin still works; tell them the chats will appear as threads.
- Paste the filled-in instructions into the Project's instructions.
- Each research log's .md copy is saved into the Project, so later chats in the Project can find earlier findings.
- After the first test ancestor (step 9), check with the user that the new chat appears under the Project in the sidebar.

## 9. First research session

Example request: "Research Mary Example, FamilySearch ID ABCD-123, born 1874 in Tuscarawas County, Ohio."
Pick a deceased ancestor the user knows well so they can judge the results.

Tips to keep usage down (tell the user once, briefly):
- One ancestor per chat; start a new chat for each person or rerun.
- Add "with story" or "no story" to the request so Claude doesn't have to ask.
- After fixing the tree, say "fixed" (or "fixed actions 1 and 3") — a rerun re-checks FamilySearch only and doesn't repeat the site searches.
- Claude searches only the sites for the countries the ancestor lived in, so there is no need to sign in to every site every time.
- A lighter model (e.g. Sonnet) is usually enough for reruns and straightforward ancestors.
- To see where a session's usage went, ask "explain my usage" at the end of that chat.
