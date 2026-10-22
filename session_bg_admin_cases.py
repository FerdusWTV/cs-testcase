"""Admin Panel cases for the Sessions Page Background options (Connect Studio, suite 7).

Source: wtv.sharestudio2.0 branch `session-bg-new` (b8b868b6, 1f8726e0), not yet
merged to develop. Branding gets a Disable / Color / Image choice for the sessions
page background instead of the always-visible image upload from CONST-2297.
Only the chosen option's value is kept: the payload carries
disableSessionBackgroundColorAndImage, sessionsPageBackgroundColor (colour only)
and sessionsPageBackgroundImage (cleared unless Image).

When the branch merges, retire the develop-era case 'Check the Sessions Page
Background Image upload is shown' under Branding & Asset Section, because the drop
zone is now only shown for the Image option.

Run `sync_admin_updates.py --cases session_bg_admin_cases`.
"""

SUITE_ID = 7

BRANCH = "Build from branch session-bg-new (not yet on develop)."

# Section path (tuple, top level first) -> [(title, preconditions, steps, expected)]
CASES = {

    ("Create Portal", "Branding", "Sessions Page Background", "Functional"): [
        ("Check the sessions page background options",
         f"{BRANCH} The Branding step of Create Portal is open for a new portal.",
         "1. Find the 'Sessions Page Background' field.",
         "Disable, Color and Image are offered as a button group and Disable is selected by default; no colour picker or drop zone is shown."),
        ("Check selecting Color shows the colour picker",
         f"{BRANCH} The Branding step is open.",
         "1. Select Color under Sessions Page Background.",
         "A 'Background colour' field is shown with #ffffff preselected and no image drop zone."),
        ("Check selecting Image shows the drop zone",
         f"{BRANCH} The Branding step is open.",
         "1. Select Image under Sessions Page Background.",
         "An image drop zone is shown and no colour picker is shown."),
        ("Check saving a sessions page background colour",
         f"{BRANCH} The Branding step is open; browser network tab is open.",
         "1. Select Color and pick #123456.\n2. Click Save & Next.\n3. Inspect the branding request.",
         "The request carries disableSessionBackgroundColorAndImage=false, sessionsPageBackgroundColor='#123456' and sessionsPageBackgroundImage=null, and the branding is saved."),
        ("Check saving a sessions page background image",
         f"{BRANCH} The Branding step is open; browser network tab is open.",
         "1. Select Image and upload a JPG or PNG under 1 MB.\n2. Click Save & Next.\n3. Inspect the branding request.",
         "The image is sent as the sessionsPageBackgroundImage file, disableSessionBackgroundColorAndImage=false and sessionsPageBackgroundColor=null."),
        ("Check Image without an uploaded file is rejected",
         f"{BRANCH} The Branding step is open.",
         "1. Select Image and do not upload a file.\n2. Click Save & Next.",
         "Nothing is saved and 'Required' is shown under the drop zone."),
        ("Check the Required error clears after uploading an image",
         f"{BRANCH} The 'Required' error is shown under the sessions page background drop zone.",
         "1. Upload a valid image.",
         "The 'Required' error disappears."),
        ("Check the Required error clears when switching option",
         f"{BRANCH} The 'Required' error is shown under the sessions page background drop zone.",
         "1. Select Color or Disable.",
         "The error disappears and the branding can be saved."),
        ("Check saving with Disable selected",
         f"{BRANCH} A portal has a sessions page background colour saved.",
         "1. Select Disable.\n2. Click Save & Next.\n3. Inspect the branding request.",
         "The request carries disableSessionBackgroundColorAndImage=true, sessionsPageBackgroundColor=null and sessionsPageBackgroundImage=null."),
        ("Check switching from Image to Color clears the stored image",
         f"{BRANCH} A portal has a sessions page background image saved.",
         "1. Select Color, pick a colour and click Save & Next.\n2. Reopen the Branding step.",
         "Color is selected with the saved colour, and selecting Image shows an empty drop zone because the old image was cleared (sessionsPageBackgroundImage=null was sent)."),
        ("Check switching from Color to Image clears the stored colour",
         f"{BRANCH} A portal has a sessions page background colour saved.",
         "1. Select Image, upload an image and click Save & Next.\n2. Reopen the Branding step.",
         "Image is selected with the uploaded image previewed, and the request sent sessionsPageBackgroundColor=null."),
        ("Check a saved colour reopens with Color selected",
         f"{BRANCH} A portal has a sessions page background colour saved.",
         "1. Reload and open the Branding step.",
         "Color is selected and the colour field shows the saved value."),
        ("Check a saved image reopens with Image selected",
         f"{BRANCH} A portal has a sessions page background image saved.",
         "1. Reload and open the Branding step.",
         "Image is selected and the saved image is previewed with its name and size."),
        ("Check the disable flag reopens as Disable even with a stored colour",
         f"{BRANCH} A portal's branding has disableSessionBackgroundColorAndImage=true and a sessionsPageBackgroundColor still stored.",
         "1. Open the Branding step.",
         "Disable is selected; the disable flag takes priority over the stored colour or image."),
        ("Check an existing portal with no sessions background opens as Disable",
         f"{BRANCH} A portal saved before this feature, with no sessions background values.",
         "1. Open the Branding step.",
         "Disable is selected and saving keeps the portal without a sessions page background."),
        ("Check an unchanged sessions page background image is not re-uploaded",
         f"{BRANCH} A portal has a sessions page background image saved; browser network tab is open.",
         "1. Keep Image selected and change only a brand colour.\n2. Click Save & Next.",
         "No sessionsPageBackgroundImage file is sent, the request does not null the image, and the saved image stays in place."),
        ("Check a sessions page background image over 1 MB is rejected",
         f"{BRANCH} Image is selected under Sessions Page Background.",
         "1. Drop an image larger than 1 MB onto the drop zone.",
         "The toast 'The file you have upload exceeds the maximum size limit' is shown and no preview is added."),
        ("Check the selection is kept when returning to Branding before saving",
         f"{BRANCH} The Branding step is open.",
         "1. Select Color and pick a colour.\n2. Move to the next step with Save & Next, then go back to Branding.",
         "Color is still selected with the chosen colour."),
        ("Check the chosen sessions background shows on the portal",
         f"{BRANCH} The portal side runs branch session-bg-redesign.",
         "1. Save the sessions page background as Color, publish, and open a webcast page on the portal.\n2. Repeat with Image, then with Disable.",
         "The portal webcast page shows the colour, then the image, then no background, matching each saved option."),
    ],

    ("Create Portal", "Branding", "Sessions Page Background", "UI"): [
        ("Check the sessions page background option group styling",
         f"{BRANCH} The Branding step is open.",
         "1. Inspect the Sessions Page Background field.",
         "The options render as a solid button group in the order Disable, Color, Image, matching the login page background option group, and Dark mode sits below as its own field."),
        ("Check the sessions page background colour field",
         f"{BRANCH} Color is selected under Sessions Page Background.",
         "1. Inspect the colour field.",
         "It is labelled 'Background colour', nested under the option group, with the same picker and hex input as the login background colour."),
        ("Check the Required error styling",
         f"{BRANCH} The 'Required' error is shown for the sessions page background image.",
         "1. Inspect the message.",
         "'Required' is shown in the branding error style directly under the drop zone."),
    ],
}
