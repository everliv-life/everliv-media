# Hourly social monitoring: prompt v2 (TikTok native scheduling), prepared 10 Dec 2026

**Status:** prepared but NOT yet applied. A scheduled task's prompt can only be changed after the founders confirm it in chat. Apply it to `trig_01K7E9JjEYzmnz5RXBHfsdAD` ("EverLiv social monitoring (hourly)") on approval.

**Changes from v1:**
1. Step 0 records the Dec 10 carousel recovery as RESOLVED. It adds native-post failure signals and the moderation/appeal rule, and removes the Metricool spam-risk retry.
2. New step 0a, TikTok native scheduling. Every cycle it converts any active Metricool TikTok record within 30 days to a TikTok Studio scheduled post (SOP section E.2). It schedules as far ahead as the Studio window allows, runs the content-diversity check, verifies each post after it goes live, and follows up on the Metricool support reply.
3. Step 0b applies to natively scheduled TikTok posts too.
4. CHECK step 1 adds TikTok System Notifications. Step 6 adds Metricool support replies.
5. Escalation list replaced with the directive's list: account warning or restriction; material unresolved publishing failure; security concern; founder authentication; material operational risk. Routine items go to the weekly report.
6. LIMITS: no connection changes (Metricool disconnect/reconnect, OAuth grants) without founder approval. Clipboard rule restated.

The full v2 prompt text is in the everliv-media repo at docs/monitor-prompt-v2-tiktok-native-2026-12-10.txt (branch media/car-v5-tiktok-recovery-2026-12-10).
