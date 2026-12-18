# Issue #59 local credential and sensitive-data audit

The PNEC frontend and backend release candidate had no confirmed credential finding in the inspected text or production-configured artifact. The separate Events Portfolio checkout contains credential-shaped material that requires owner review. Treat those values as exposed until their owner establishes provenance and revokes or rotates any live credentials.

| Scope | Local verification | Disposition |
| --- | --- | --- |
| PNEC frontend and backend, including review and release-candidate worktrees | Gitleaks 8.30.1 filesystem and Git scans with full redaction. Git scans included local refs, remote-tracking refs stored locally and reflogs. Reviewed configuration templates, workflows, deployment settings, runtime frontend variables and build exclusions. | A generic-key match in `docs/MORTENSON-REDESIGN.md:156` and its historical copies was prose about an API fixture. No provider key or login value was present in the matched phrase. |
| Earlier worktrees, development evidence and recovery bundles | Filesystem scans of accessible phase directories, prior production snapshots and SQLite rehearsal evidence. Eight Git bundles were cloned into private local mirrors and their refs scanned. | The same frontend documentation match recurred. The mirrors left original bundles and refs intact. |
| Production-configured static artifact | Built locally and scanned with Gitleaks. Injected harmless sentinel environment, instance, key, SQLite, log and recovery-bundle files into a disposable build source. | The build excluded every sentinel. The production builder now rejects private artifact types found in its output. |
| Private CMS drafts | Reviewed authorization and response headers. | Draft CSS now returns `private, no-store`. Published CSS retains its 60-second public cache policy. A local route regression covers guest denial, authenticated draft access and published caching. |
| Separate Events Portfolio checkout | Local filesystem scan, targeted Git history scan of the flagged paths and manual check of tracked-file metadata. The targeted history scan reproduced the same ten source findings. A bounded history scan returned 24 occurrences across 13 paths, including repeated matches across commits. `.env` is tracked and contains populated credential fields. Source also contains provider-key matches. | Owner action remains open. No portfolio file or Git ref was changed. |

## Events Portfolio operator follow-up

The redacted locations and remediation actions are in the private local owner report in the Phase 9B evidence directory. The candidate keeps only the audit classification. Historical local commits and recovery checkpoints remain intact.

## Limits

The scanner identifies known patterns in accessible text. It cannot prove absence of secrets, identity data or screenshots containing private records. Git inspection covers available local refs, bundles and reflogs. Historical image pixels, binary databases, EXIF and remote retained copies did not receive exhaustive forensic inspection. The ancillary Events Portfolio had an exact-path scan and a broader text history scan capped at 2 MiB per file, excluding generated site output and the images directory. The uncapped history scan was stopped after the broader text scan completed. Credential validity, production exposure and access logs were outside the local verification. Runtime test credentials belong to disposable loopback fixtures and are kept in private directories. Raw scanner reports and fixture logs remain outside Git in the local Phase 9 evidence directory.
