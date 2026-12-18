# VineOP Media (Vinedentity company file store)

Company repository for public-ready client images, video, flyers and documents. Claude sessions (VineWEB, VineBUZZ, VineCONNECT and others) read and write here automatically, so nobody has to upload or download a file by hand.

**This repo is PUBLIC.** Anything pushed here can be opened by anyone with the link. Put only files that are meant to be public or that must be attached to a client email, text, post, website or Google page. Never put contracts, invoices, logins, tokens, IDs, private client documents, personal photos of private people or anything a client has not cleared. Private files go through a private route (see "Private files").

## Folder layout
```
clients/<client-slug>/
  web/<YYYY-MM>/       website images, flyers (PDF or image), page assets
  seo/<YYYY-MM>/       SEO exports, reports meant to be shared with the client
  google/<YYYY-MM>/    Google page (Business Profile) photos, posts, logos
  docs/<YYYY-MM>/      PDFs and documents to attach to emails or texts
  video/<YYYY-MM>/     video clips (MP4 H.264 + AAC)
  images/<YYYY-MM>/    general images
  brand/               logos and brand kit for that client
```
Existing client folders (bambinos, bni-aiken-networks, triple-s-snacks and others) keep their current layout; use the layout above for new work.

## Rules
- Folder name = client slug in lowercase with hyphens. No folder or file names that start with "_" (GitHub Pages ignores them).
- File names: letters, digits, hyphen, underscore, dot only. Put the date and version in the name (example `events-2027-calendar_2026-12-18_v1.pdf`).
- Flyers and documents are PDF or an image, never .docx (clients cannot open them from a link).
- Video: MP4 H.264 + AAC. Compress before pushing. Keep single files well under 50 MB.
- Real client photos and logos first; stock only as a fallback.
- Never rewrite history or delete other people's files. To undo, add a new commit.

## How the automation uses it
- Claude pushes with git to `clients/<slug>/...` and uses the raw link `https://raw.githubusercontent.com/vinedentity-hq/vineop-media/main/clients/<slug>/<path>` or the Pages link `https://vinedentity-hq.github.io/vineop-media/clients/<slug>/<path>`.
- Files that must go in VineHUB emails, texts or Social Planner posts are first uploaded to VineHUB Media Storage (see the Project doc VineOP-Attachment-and-Media-Rules.md) so the link stays inside VineHUB. This repo is the source copy and the public host for websites and Google pages.
- Every run confirms the link opens (HTTP 200 and the right content type) before it is used anywhere.

## Private files
Private or client-confidential files do not go here. Keep them in the Project docs or a private company repository, and share only through the client's VineHUB record.

## Access
Members of the vinedentity-hq organization with write access. VineWEB work is authorized for Justin Graham and Brittany Graham, and for the VineWEB Tech named on a client's record for that client only.
