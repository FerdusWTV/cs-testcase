"""Portal Panel cases for the type-based sessions page background (Connect Studio, suite 8).

Source: wtv.sharestudio-portal branch `session-bg-redesign` (4cc4ece5), not yet
merged to develop. getSessionsPageBackground now lets a saved
sessionsPageBackgroundType decide (0 disabled, 1 colour, 2 image) so a stale image
left behind after switching to colour is ignored. Without a type it keeps the old
priority: disable flag, then image, then colour.

Run `sync_admin_updates.py --cases session_bg_portal_cases`.
"""

SUITE_ID = 8

BRANCH = "Build from branch session-bg-redesign (not yet on develop)."

# Section path (tuple, top level first) -> [(title, preconditions, steps, expected)]
CASES = {

    ("Sessions", "Sessions Page Background", "Functional"): [
        ("Check the colour type ignores a stale stored image",
         f"{BRANCH} Branding has sessionsPageBackgroundType=1 with a colour #123456 and an older sessionsPageBackgroundImage still stored.",
         "1. Open a session's webcast page.",
         "The background is the colour #123456 (via --page-background-color); the stored image is not shown."),
        ("Check the image type ignores a stored colour",
         f"{BRANCH} Branding has sessionsPageBackgroundType=2 with both an image and a colour stored.",
         "1. Open a session's webcast page.",
         "The image is shown as the background (via --page-background-image)."),
        ("Check the disabled type shows no background even with stored values",
         f"{BRANCH} Branding has sessionsPageBackgroundType=0 with a colour and an image still stored.",
         "1. Open a session's webcast page.",
         "No sessions page background is applied and the page has no 'new-event-page--background' class."),
        ("Check the colour type with no colour stored shows no background",
         f"{BRANCH} Branding has sessionsPageBackgroundType=1, no colour and an image stored.",
         "1. Open a session's webcast page.",
         "No background is applied; it does not fall back to the stored image."),
        ("Check the image type with no image stored shows no background",
         f"{BRANCH} Branding has sessionsPageBackgroundType=2, no image and a colour stored.",
         "1. Open a session's webcast page.",
         "No background is applied; it does not fall back to the stored colour."),
        ("Check the disable flag wins over the background type",
         f"{BRANCH} Branding has disableSessionBackgroundColorAndImage=true and sessionsPageBackgroundType=1 with a colour.",
         "1. Open a session's webcast page.",
         "No sessions page background is applied."),
        ("Check branding without a background type keeps the old priority",
         f"{BRANCH} Branding has no sessionsPageBackgroundType, with both an image and a colour stored.",
         "1. Open a session's webcast page.",
         "The image is shown; with only a colour stored the colour is shown, and with neither there is no background."),
        ("Check switching the background in admin updates the portal",
         f"{BRANCH} Admin runs develop (PR #967 or later); a portal is saved with a sessions page background image.",
         "1. In admin Branding, switch Sessions Page Background to Disable and save.\n2. Reload the portal webcast page.",
         "The webcast page now shows no background, not the old image. (Admin no longer offers Color since 11d28618; type 1 only comes from portals saved before that.)"),
    ],
}
