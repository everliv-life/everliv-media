# SOP: pre-scheduling caption check and sender-account check (permanent; founders' Dec 7 directive, s.2–3)

Both checks are part of the existing preparation and scheduling steps. They are not a new monitor, and neither one asks the founders for an approval.

> **Revised 10 Dec 2026 (founders' "TikTok — Publishing Reliability and Permanent Workflow" directive):** TikTok is no longer published through Metricool. All approved TikTok posts are scheduled in TikTok Studio's native scheduler (section E). Section C, case 6 is superseded for TikTok by section E. Metricool remains in use for TikTok analytics and for every other network.

## A. Caption check (every post, before create, update or reschedule in Metricool)
1. Build the exact final post (text, providers, network data) and run `python3 tools/caption_check.py post.json` from the everliv-media repo (commit ece2d02). Exit code 2 means do not schedule; fix the caption first.
2. **Limits enforced.** Each network is counted by its own rule; characters and bytes are not interchangeable.

   | Network | Counting rule and limit | Source |
   |---|---|---|
   | Threads | 500 **characters**, except that each emoji counts as its UTF-8 byte length (so "·" counts as 1). At most 5 links. | Threads API docs, Posts > Limitations. Observed: Nov 23 A04 (663 chars) and Dec 5 Brooke (536 Threads-counted chars) both failed with "Media container not created by unknown cause". The Dec 7 recovery caption is 490 chars (497 bytes). |
   | X | 280 **weighted** characters (twitter-text v3). Latin and common punctuation weigh 1; CJK and emoji weigh 2; each URL counts as 23. Standard account. | X counting rules |
   | Instagram | 2,200 characters; at most 30 hashtags | Instagram |
   | TikTok | 2,200-character caption (4,000 in the Studio web uploader); 90-character title | TikTok |
   | YouTube | Title of 1–100 characters with no < or >; description up to 5,000 **bytes** | YouTube |
   | Bluesky | 300 **graphemes** | Bluesky |
3. **AI-presenter disclosure (standard v2.1, RST-028).** Posts tagged brooke_, lena_ or sofia_, or worded "AI-generated", fail unless the native flag is set where Metricool supports one:
   - IG/FB `isAiGenerated`
   - TikTok `isAigc` (natively: TikTok Studio "AI-generated content" toggle)
   - YouTube `isAiGeneratedContent`

   On Threads and X there is no native flag. The check warns if the caption has no AI wording; the on-screen line then carries the disclosure. Metricool does not persist Threads `isAiGenerated` (confirmed Dec 5 and Dec 7).
4. **Duplicates.** Recover a failed post by updating the same uuid. Never create a second post for the same content. Re-read the queue after every change.
5. **Repeated failures.** Never retry an identical failed post. Change the cause first: caption, media or settings.
6. The existing daily Metricool check (8:47 PM) also reads the queue for the next 48 hours, so captions past these limits are caught again there.

## B. Sender-account check (every external message: email, form, support ticket)
1. Before sending, confirm the sending account is an authorized **@everliv.life** address. For Gmail, the `viewUrl` / `authuser`, or a draft's From line, must show @everliv.life.
2. If the connected account is anything else (for example jeff@mrgoodseats.com): do not send.
   - Use an existing authorized EverLiv channel instead, such as a vendor's in-app support chat signed in as support@everliv.life.
   - Or keep the message as an unsent draft in that EverLiv channel.
   - Or record the text in the project for later sending.
3. Never send EverLiv correspondence from another business's account.
4. Never disconnect, change or replace another business's email connection.
5. **Incident, Dec 7:** a Metricool support email (subject "Threads video publishing fails…") went from jeff@mrgoodseats.com. The founders don't need to resend it. The root cause has since been found (caption length), so no follow-up is needed unless the Dec 7 12:30 PM Threads publication fails. Any follow-up goes from support@everliv.life or through Metricool's in-app support while signed in to the EverLiv Metricool account.
6. These rules are shared with all departments through the register (MKT-012).

## C. Automated publishing recovery (founders' Dec 7 directive "Automated Publishing Recovery and Product Accuracy", s.2)
**Purpose:** routine publishing failures are recovered without founder intervention. Founders are contacted only for the escalation cases in section E.6 (account warning or restriction, material unresolved failure, security concern, founder authentication, material operational risk).

**Where it runs:** the hourly social monitoring task (step 0) and the existing daily Metricool publication check. Any Marketing session that finds a failure applies the same rules.

**Universal rules:**
- One recovery attempt per failure.
- Always use the same scheduled record (same uuid).
- Never create a second post, and never use another publishing route to get around platform enforcement or a moderation decision.
- Run the caption check (A) before every update.
- Re-read the queue after every change.
- Verify actual publication afterwards: PUBLISHED with a publicUrl, plus for TikTok the post listed once on the profile. "Sent" or AWAITING_CONFIRMATION is not proof.
- The publishing log is the memory between runs: read it before retrying, so no uuid gets a second attempt.

| # | Failure type | How it shows | Automatic action | Escalate? |
|---|---|---|---|---|
| 1 | Temporary technical / connection failure | timeout, 5xx, rate limit, token refresh, Metricool processing error | Reschedule the same record once, unchanged, to the next normal slot for that network: at least 60 min away and at least 3 h from that network's nearest other EverLiv post. Respect any wait the error names | Only if the retry also fails |
| 2 | Platform outage | platform status down, widespread errors | Wait for the next run, then recover as in 1 | No |
| 3 | Caption length violation | network limit exceeded (e.g. Threads > 500) | Shorten without changing substance: drop a hashtag, a duplicate line, or the link where link-in-bio applies. Never touch prices, warnings, disclosures, AI lines, product-accuracy clarifications or claim qualifiers | Yes, if it can't fit without changing substance |
| 4 | Media formatting problem | unsupported type, ratio or size (e.g. PNG on a TikTok photo post) | Same approved pixels and frames in a compliant container/format (PNG→JPEG q≥95, MP4 faststart/AAC re-mux); confirm the content is unchanged; update the same record once | Yes, if a new creative would be needed |
| 5 | Missing required disclosure | TikTok own-brand disclosure, AI flags (standard v2.1), YouTube `madeForKids` | Set the flag on the same record. A disclosure is never removed | Only if it can't be set |
| 6 | TikTok spam-risk rejection | "The post has high spamming risk." / reason `spam_risk` | **Superseded by section E** (TikTok is scheduled natively; no Metricool TikTok records should be active). A legacy record found in ERROR: no Metricool retry; inspect TikTok Studio; if no warning or restriction is visible and the content is compliant, publish the same approved asset and caption once natively, then set the record to draft | Yes, if any warning or restriction exists |
| 7 | Content policy violation | platform says the content breaks a rule | Never retry, repost elsewhere or change method. Determine the cause; correct it or file the in-app appeal before any further publication of that content | Yes |
| 8 | Account-level restriction | ban, suspension, posting restriction | Stop all posting attempts on that account | Yes |
| — | Threads video "Media container not created" | | Check the caption length first (root cause found Dec 7). If too long, handle as 3; otherwise skip | No |

**Cross-department closure (s.4):** when Marketing finds a storefront, ingredient, claims or product-accuracy issue, it opens a row in the shared register (Google Sheet `1yPJPIMH…`, WRITE PROTOCOL v2) with the responsible department. Marketing verifies the live result before closing; the founders are not asked to relay it. Example: MKT-016 (Research) and MKT-017 (Restructuring), Oat Milk Honey Soap.

**Product-accuracy holds:** the checks also enforce holds listed in the publishing log before posts publish. Current holds:
- **Oat Milk Honey Soap:** no "oat milk" without the oatmeal/goat-milk clarification, no dairy-free or vegan wording, and no gluten-free claim until Research rules on it (MKT-016).
- **Magnesium label-read posts:** held pending Research (RST-037).

Only the affected placement is corrected or deferred; the rest of the campaign runs.

## D. Final version-match check (founders 8 Dec 20:38 ET, s.1). Runs immediately before every send, schedule, activation or ad submission
This is a step inside A, B, C and E, not a separate process. It applies to email, social, ads, creator outreach and any other commercial content.

**Cause it prevents:** the Dec 8 launch email went out as an earlier draft (old subject, hero, footer without 18+, wrong terms link). Every check had passed, but on the wrong version.

1. **Name the source of truth.** Use the latest approved version: the founder-approved doc/asset, or the corrected template. Record its path and version or Drive ID in the publishing log entry.
2. **Read back what will actually go out,** not the draft in the chat. For Metricool, use getScheduledPosts. For TikTok Studio, read the description editor text by script and check the scheduled badge and cover in Studio Posts. For Shopify Email, use the campaign preview and test send. For Gmail, use the draft's From line, recipient and body.
3. **Compare field by field with the source of truth:**
   - subject line, preview text and caption text;
   - creative asset (Drive ID or file hash) and product imagery (approved masters only, never digitally altered; no pack showing a Research-flagged label line unless Research has cleared it);
   - product claims against Research clearances and current holds (RST-037, RES-022/023/025/028, MKT-014). Product names are covered too: wherever Energy Strips is named, "Energy Strips contain caffeine." must appear;
   - prices, member prices and promotional terms, against the live product page at send time;
   - required disclosures: the CoQ10 caution, membership 18+ / CA / NC / terms link, AI disclosure (standard v2.1, per asset and per platform), #ad / affiliate wording;
   - destination links, UTMs and CTA (open each link);
   - audience, segment and publishing settings (network, date, autoPublish, boost fields = none).
4. **A discrepancy that is within existing authorization** (the approved wording or asset simply was not carried over): fix it on the same record, then read it back again. **A material change** (new claim, new price or terms, new creative): hold that item only and escalate. Nothing else is held.
5. **Log one line** in the publishing log or register: what was compared, its source and the result. No founder approval step is added.

**Applied 2026-12-09 ~01:40Z (first run):**
- **Scope:** every non-draft post scheduled Dec 9 to Jan 31 (Metricool read-back), scanned for RST-037 / RES claim terms.
- **Fixed:** 3 Dec 12 "pullulan" posts (Threads, IG, FB) named Energy Strips without the caffeine line, so "Energy Strips contain caffeine." was added. New ids 460189746 / 460189752 / 460189759; uuids unchanged. The X version does not name Energy and was left unchanged.
- **No claim needing removal or revision** under RST-037 was found in any scheduled caption.
- **Imagery (corrected after founders' 8 Dec 20:45 ET guidance):** the Dec 9 Magnesium label-read posts show the real bottle, whose front line reads "...bones, joints, and restful nights.*". Research rates the joints claim as not supported (RST-037 Part 2). Legibility at viewing size is **not** a basis for running imagery that shows an unsupported label claim. All 4 posts were set to **draft (held)** on 2026-12-09 ~01:47Z, pending Research's ruling or an approved alternative image (RST-037 R). Other scheduled imagery showing real packs with Research-flagged label elements (Iron "Natural Extracts", GMP badge, NAD+ "cognitive") was referred to Research. Marketing holds whatever Research names.
- **Rule for imagery:** packs are never digitally altered. Cropping a claim out of an image does not fix the physical label; label corrections go through RST-037 with Research and Restructuring.

## E. TikTok native scheduling (permanent; founders' "TikTok — Publishing Reliability and Permanent Workflow" directive, 10 Dec 2026)

### E.1 Why (evidence, 10 Dec 2026)
| Date (ET) | Post | Route | Result | Reason Metricool received |
|---|---|---|---|---|
| 6 Dec 19:00 | C05 "Small enough for every stocking" video (uuid 7973358231344597444) | Metricool API | Rejected; the unchanged retry at 21:10 published (7716378693723114765) | `spam_risk` (Metricool email, 6 Dec 7:03 PM) |
| 9 Dec 15:30 | NPA flagship video (461367211, uuid -8466298867325255270) | Metricool API | Rejected; recovered natively (7717409281330498830) | "The post has high spamming risk." |
| 10 Dec 10:00 | CAR v5 6-image photo post (uuid -5718563974221377854) | Metricool API | Rejected; recovered natively at 10:10 ET (photo 7717692930659585293) | `spam_risk` (Metricool email, 10 Dec 10:02 AM) |

- TikTok's Content Posting API documents four spam codes: `spam_risk_too_many_posts` (too many API posts in 24 h), `spam_risk_user_banned_from_posting`, `spam_risk_text` (caption judged spammy) and the generic `spam_risk` (the request as a whole judged risky). The two emails we hold both show the generic `spam_risk`, not the too-many-posts, text or ban codes.
- Metricool's troubleshooting guide (section 9): do not retry from Metricool; check the TikTok account status and appeal in-app if needed; if the account can still publish, reconnect it, because Metricool's access "expires for security reasons after this type of alert"; Metricool cannot override TikTok's decision.
- Every native TikTok Studio upload of the same content has gone through.
- **Account status (10 Dec, ~17:30Z):** TikTok Studio Home and Posts show no warnings; all posts are public ("Everyone"); TikTok's System Notifications show promotions only. The detailed "Account status" page exists only in the TikTok mobile app and was not checked (not reachable from the web).
- **Metricool authorization (10 Dec):** Connections shows "TikTok business – everliv_life" connected, with no reconnect prompt (LinkedIn, by contrast, shows "Reconnect"). No reconnection was made; that would grant new OAuth permissions and needs founder approval.
- **Metricool support** was contacted 10 Dec (~17:40Z, in-app chat signed in as the EverLiv account, replies to support@everliv.life). We asked for the original TikTok error codes and publish_ids for all three rejections, whether reconnection is required, whether there is a known integration issue, and the number of TikTok API posts in the 24 h before each rejection. Reply pending.
- **Cause not established.** The evidence does not show that Metricool is responsible. TikTok judged three API requests risky, while native uploads of the same content passed. Possible contributing factors: the API route's stricter checks, closely similar content (3 Multivitamin/CoQ10 posts in 2 days), and the 9 Dec delete-and-repost.

### E.2 Workflow (every approved TikTok post)
1. **Source of truth:** the approved master and the grid-safe cover in Drive (named in the publishing log), plus the approved caption, hashtags and disclosures. static.metricool.com copies are not used, because the workspace cannot reach them.
2. **Upload:** TikTok Studio > Upload (Videos tab for video, Photos tab for photo carousels). `file_upload` takes the master (10 MB per call).
3. **Description:** clear the prefilled filename first (End, then Backspace). Type the approved caption exactly, pressing Escape after each hashtag. Verify the editor text by script; it must be identical.
4. **Cover:** Edit cover > Upload cover > the approved grid-safe cover. Check that the 3:4 profile crop shows all wording, the logo and the product, then Save.
5. **Disclosures:** Show more > Disclose post content ON > "Your brand". AI-generated content ON only where the publishing log's per-asset table says so (e.g. STRIPS v1.3.1, Model E). Who can see: Everyone.
6. **Schedule:** When to post > Schedule > "Allow" (scheduled-storage notice) > approved date and time in "(GMT-5) Local Time" (Eastern) > Schedule.
7. **Confirm scheduling:** Studio > Posts shows the post with the badge "Dec dd, hh:mm (GMT-5) New York" and the correct cover.
8. **Single schedule:** only after step 7, set the matching Metricool record to draft (full original content, `draft:true`), then re-read the queue. No TikTok record in Metricool may be `draft:false`.
9. **After the slot:** verify the public URL: public, plays, exact caption, "Promotional content" label, AI label where required, correct cover on the live grid, one copy. Log the URL and "grid cover OK".
10. **Window:** schedule each approved post as soon as it is approved, as far ahead as the Studio date picker allows. On 10 Dec the picker offered dates through at least 2 Jan, more than three weeks ahead.
11. **Unsupported format:** use the nearest supported native route (e.g. Photos tab for a carousel) and log it. Never switch to another third-party tool without founder approval.

### E.3 Rolling automation
The hourly social monitoring task runs step 0a every cycle. It finds any approved TikTok record that is still active in Metricool within 30 days, converts it with E.2 before its slot, and verifies each native post after its slot. Routine scheduling, verification, troubleshooting and corrections are done without founder involvement. Founders never have to publish manually.

### E.4 Content diversity
- Before scheduling, review the coming TikTok calendar for consecutive posts with substantially the same product, message, caption or format.
- Rotate among product education, wellness routines, ingredient transparency, Curated Sets, Member Price Club, oral strips, active lifestyle, beauty/skincare, ambassador commercials and seasonal wellness.
- Approved posts may be reordered among approved TikTok slots within the same week, keeping the frequency. Caption or creative changes need founder approval.
- Keep at least 3 h between TikTok posts.
- No arbitrary hashtag limits.
- **Applied 10 Dec:** the 9 Dec flagship and the 10 Dec carousel both featured Multivitamin + CoQ10, and the approved 11–13 Dec order (Multivitamin → Strips → CoQ10) would have made three Multivitamin/CoQ10 posts in a row. The order was changed to Strips (11 Dec 10:00) → Multivitamin (13 Dec 10:00) → CoQ10 (15 Dec 18:00, the approved TikTok slot left free when the duplicate flagship was drafted). Same count, same assets, same captions.

### E.5 Platform compliance
- Never retry rejected content, and never use another route to get around a platform restriction or moderation decision.
- If TikTok rejects or removes content for moderation reasons: find the cause in TikTok Studio, then correct it or file the in-app appeal before any further publication of that content.
- Keep "Your brand" (promotional content) and AI-generated disclosures accurate on every post.

### E.6 Reporting and escalation
- Routine issues that are resolved independently go into the monitoring log's notes and the weekly management report, not founder notifications.
- **Escalate immediately only for:** an account warning or restriction; a material unresolved publishing failure; a security concern; a genuine need for founder authentication (e.g. a Metricool TikTok reconnection or OAuth grant); a material risk to marketing operations.
- Clipboard protection and information security rules apply to every step: no clipboard use, and only @everliv.life correspondence.
- No expenditure.

### E.7 Native schedule as of 10 Dec 2026, ~17:55Z
| Slot (ET) | Asset (Drive) | Cover (Drive) | AI label | Metricool record (now draft) |
|---|---|---|---|---|
| Fri 11 Dec 10:00 | STRIPS v1.3.1 6-tin poster-hold 1G6H1SSMF18zW7BZGnZmu6mrzIhjIFoUv | safecover-strips14 1s4prCu3ThBmtRRvrk8Sobxqi11JWN441 | ON | uuid -7413883488854390279 (id 462805260) |
| Sun 13 Dec 10:00 | MULTI v7.2 1v7Yr2Nl2-DiKflUM33Yr3dSY9SL-pmot | safecover-multi10 1kcNgwms8VYQRyYhGyjPx3cwqKYPpOkTU | OFF | uuid -658055813859946648 (id 462805280) |
| Tue 15 Dec 18:00 | COQ10 v7 poster-hold 1PqmnO3aJ1TUv_ERMqjpjPKbAVWekVBoG | safecover-coq10 1DHv8Yrr2bBuAQj1k40nOv1M0RTou9wH0 | OFF | uuid -9031990897670405295 (id 462809475) |

- All three: Disclose post content ON + "Your brand", Everyone, captions identical to the approved kit, and TikTok's "Content check lite" reported no issues.
- Also a draft: 461454305 (15 Dec flagship duplicate).
- The Drive file "EverLiv-TikTok-FAQ-v8 (Dec 15 slot, pending approval)" is **not** approved and was not scheduled.
- No approved TikTok content exists after 15 Dec. New posts are scheduled natively as soon as they are approved.
