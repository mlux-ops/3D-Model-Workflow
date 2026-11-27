# SHB SOP loading and link access review, R01

**Review date:** 2026-11-25  
**Purpose:** Record verified SOP loading failures for owner review. This is an access and file-integrity check, not a substantive review or proposed rewrite of SOP rules.

## Executive finding

The five live Claude artifact links referenced by the SHB SOP library and staff feedback prompt currently return a Claude **Page not found** page in the signed-in SHB Studio session. This is a genuine link-destination failure affecting access to the live artifacts.

The SOP content files themselves did load through the authenticated Google Drive connector. All five November 23 PDF snapshots returned readable extracted text and complete final-page markers. The available Markdown SOP snapshots in `09 Claude Project/sop` also loaded and returned non-empty content. I found no evidence that those source PDFs or Markdown files are corrupt or truncated.

Therefore, classify this as **five broken live-artifact links**, not five corrupt SOP files.

## 1. Live artifact links tested

Each link was opened in the current signed-in SHB Studio Claude session. Each destination displayed the page title **Page not found – Claude** and the page heading **Page not found**.

| SOP | Shortcut file in `01 SOP` | Target tested | Observed result |
|---|---|---|---|
| Agent Constitution | `00 SHB Agent Constitution (live).url` | https://claude.ai/artifact/YbNSSoyPsJokuEVXNBkHqL | Page not found |
| Drawing Production | `SHB Drawing Production SOP (live).url` | https://claude.ai/artifact/5T57Tjm5S6jmErGMc1BjdS | Page not found |
| Operations | `SHB Operations SOP (live).url` | https://claude.ai/artifact/VjoFyi46riGdZg75uk285R | Page not found |
| Overseas Procurement | `SHB Overseas Procurement SOP (live).url` | https://claude.ai/artifact/EPNc2Wqzjx5yLG1WdFGt8Y | Page not found |
| Accounting | `SHB Accounting SOP (live).url` | https://claude.ai/artifact/HNpG2uMHueRvgf9frEUnQz | Page not found |

The five `.url` shortcut files are not empty or malformed. Their raw contents are 75-byte Windows Internet Shortcut records containing the URLs shown above. The Drive text extractor returns empty text for this shortcut MIME type, but the raw bytes confirm the target URL. That empty text-extraction result is not a missing-SOP-content error.

The test establishes the observed failure only. It does not establish whether the artifact targets were deleted, moved, or are failing because of access or legacy-link handling.

## 2. SOP source files tested

### November 23 PDF snapshots in `01 SOP`

All five PDFs were fetched through Google Drive and returned readable text. The extracted terminal page marker matched the expected final page for every file.

| PDF snapshot | Extracted final page marker | Result |
|---|---:|---|
| `00 SHB Agent Constitution - 2026-11-23.pdf` | 3 of 3 | Loaded, complete marker |
| `01 SHB Drawing Production SOP - 2026-11-23.pdf` | 19 of 19 | Loaded, complete marker |
| `02 SHB Operations SOP - 2026-11-23.pdf` | 14 of 14 | Loaded, complete marker |
| `03 SHB Overseas Procurement SOP - 2026-11-23.pdf` | 16 of 16 | Loaded, complete marker |
| `04 SHB Accounting SOP - 2026-11-23.pdf` | 9 of 9 | Loaded, complete marker |

### Markdown snapshots in `09 Claude Project/sop`

All of the following files were fetched successfully through Google Drive. Character counts below are the returned text lengths, not estimates of page counts.

| Markdown file | Returned characters | Result |
|---|---:|---|
| `00-agent-constitution-2026-11-25.md` | 5,863 | Loaded, non-empty |
| `01-drawing-production-sop-2026-11-25.md` | 37,825 | Loaded, non-empty |
| `02-operations-sop-2026-11-25-r2.md` | 28,008 | Loaded, non-empty |
| `03-overseas-procurement-sop-2026-11-23.md` | 23,773 | Loaded, non-empty |
| `04-accounting-sop-2026-11-23.md` | 13,590 | Loaded, non-empty |

An additional file, `02-operations-sop-2026-11-25.md` (27,428 returned characters), also loaded. Both that file and the `-r2` file are present. The R2 suffix indicates a later revision label, but this review did not compare their substantive changes or decide which file is formally authoritative. Confirm and label the controlling copy.

The keyword scan's matches for `error`, `load`, and `loading` were ordinary SOP language, including Revit rollback-on-error instructions, building load calculations, and shipment loading. They were not file-reader or document-loading errors.

## 3. Separate local DriveFS access fault

The Windows `F:` shared-drive mount previously returned `Incorrect function` when ordinary files in the workflow folder were read using both PowerShell `Get-Content` and .NET `FileStream`. The folder could be enumerated, and the expected `G:` path was not mounted. This is a workstation / Drive for Desktop access fault affecting the mount, not a failure isolated to an individual SOP file.

The Google Drive connector successfully fetched the PDFs and Markdown files listed above, bypassing that local mount read failure. Do not mark the SOP source files corrupt on the basis of the `F:` error.

## 4. Review actions requested

1. **Restore or replace all five live artifact links.** Verify the canonical live document destinations, then update the `.url` shortcuts and the repeated links in the workflow README, `02 Agent Instructions/CLAUDE.md`, and `05 Team Input/Staff feedback prompt.md`. Do not guess replacement URLs.
2. **Confirm the authoritative Operations revision.** Both the base November 25 Markdown file and the November 25 R2 file are present. Mark one as current and the other as superseded or reference-only, if that is the owner's decision.
3. **Align the PDF fallback set with current revisions.** The five PDFs in `01 SOP` are November 23 snapshots. The available Constitution, Drawing Production, and Operations Markdown files are dated November 25. If staff are directed to use PDFs when links fail, publish dated PDF snapshots that correspond to the approved current revisions.
4. **Keep the SOP feedback process unchanged until the owner reviews it.** The Staff feedback prompt says not to edit the SOP documents directly; staff should review feedback and send comments to Kuan. This report follows that boundary and does not change SOP rules.

## 5. Evidence locations

- Workflow root: https://drive.google.com/drive/folders/1YNkFqsFupHxR6j51-7ubuK1LGEyfu7Gb
- `01 SOP` PDF and shortcut folder: https://drive.google.com/drive/folders/1hp5E_Jt6l5VfvswUqgBmyHaEGsUZXPQL
- `09 Claude Project/sop` Markdown folder: https://drive.google.com/drive/folders/1WRC14P5AgMo1m-SvDrmT7kzp20ckcVzW
- Staff feedback prompt: https://docs.google.com/document/d/1HEjOD7n5F0ZQ98Pcn5cleAF20MInZwdn/edit

## Verification boundary

This report documents access tests in the current signed-in session and successful Google Drive text extraction of the listed source files. It does not establish why the Claude artifact links return Page not found, certify the substantive correctness of SOP rules, or authorize edits to the live SOPs.
