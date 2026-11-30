"""Stage [0] outline: the WhatsApp Cloud API webhook.

Not wired up yet. When it is:
1. GET /webhook answers Meta's verification challenge.
2. POST /webhook checks the X-Hub-Signature-256 header, de-duplicates message ids,
   turns each message (text, link, image, voice note) into a ShoppingRequest,
   and runs pipeline.run() in the background so the webhook returns quickly.
3. Replies go out through the Graph API messages endpoint, a quick first answer
   followed by the full verdict.
4. Follow-ups from outcomes.schedule_follow_ups() after 24 hours need approved
   template messages.

Keep the bot shopping-only: WhatsApp's business terms bar general-purpose AI assistants.
"""
