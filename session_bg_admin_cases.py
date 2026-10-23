"""Admin Panel cases for the Sessions Page Background options (Connect Studio, suite 7).

Source: wtv.sharestudio2.0 develop (b8b868b6, 1f8726e0, 14af8726, 11d28618, merged
via PR #967 on 2026-10-23). Branding offers Image or Disable for the
sessions page background; the Color option was removed in 11d28618. The payload
carries sessionsPageBackgroundType (0 disable, 2 image),
disableSessionBackgroundColorAndImage (true for 0) and sessionsPageBackgroundColor,
which is always null. The image file is only sent for Image when a new file was
picked. On load a saved type 0/2 is kept; a legacy type 1 or the disable flag
opens as Disable; with no type a stored image opens as Image.

The first drop of this module (Disable / Color / Image) is in TestRail as cases
1169-1190. RENAMES maps the Color-era titles onto their replacements so the sync
updates those cases in place instead of leaving them stale.

Case 1032 'Check the Sessions Page Background Image upload is shown' (Branding &
Asset Section, from CONST-2297) was rewritten by ID on 2026-10-23 to point here,
since the drop zone is now only shown for the Image option.

Run `sync_admin_updates.py --cases session_bg_admin_cases`.
"""

SUITE_ID = 7

BRANCH = "Build from develop (PR #967 or later)."

# Section path (tuple, top level first) -> [(title, preconditions, steps, expected)]
CASES = {

    ("Create Portal", "Branding", "Sessions Page Background", "Functional"): [
        ("Check the sessions page background options",
         f"{BRANCH} The Branding step of Create Portal is open for a new portal.",
         "1. Find the 'Sessions Page Background' field.",
         "Image and Disable are offered as a button group and Disable is selected by default; no drop zone is shown."),
        ("Check the Color option is no longer offered",
         f"{BRANCH} The Branding step is open.",
         "1. Inspect the Sessions Page Background options.",
         "Only Image and Disable are offered; there is no Color option and no 'Background colour' picker anywhere in the field."),
        ("Check selecting Image shows the drop zone",
         f"{BRANCH} The Branding step is open.",
         "1. Select Image under Sessions Page Background.",
         "An image drop zone is shown below the option group."),
        ("Check selecting Disable hides the drop zone",
         f"{BRANCH} Image is selected under Sessions Page Background.",
         "1. Select Disable.",
         "The drop zone and any image preview are hidden."),
        ("Check saving a sessions page background image",
         f"{BRANCH} The Branding step is open for an existing portal; browser network tab is open.",
         "1. Select Image and upload a JPG or PNG under 1 MB.\n2. Click Save & Next.\n3. Inspect the branding request.",
         "The image is sent as the sessionsPageBackgroundImage file and the data carries sessionsPageBackgroundType=2, disableSessionBackgroundColorAndImage=false and sessionsPageBackgroundColor=null."),
        ("Check creating a portal with a sessions page background image",
         f"{BRANCH} Create Portal is open for a new portal; browser network tab is open.",
         "1. Fill the required branding fields.\n2. Select Image under Sessions Page Background and upload a valid image.\n3. Click Save & Next and inspect the create branding request.",
         "The create request carries the sessionsPageBackgroundImage file with sessionsPageBackgroundType=2, and the portal is created."),
        ("Check Image without an uploaded file is rejected",
         f"{BRANCH} The Branding step is open.",
         "1. Select Image and do not upload a file.\n2. Click Save & Next.",
         "Nothing is saved and 'Required' is shown under the drop zone."),
        ("Check the Required error clears after uploading an image",
         f"{BRANCH} The 'Required' error is shown under the sessions page background drop zone.",
         "1. Upload a valid image.",
         "The 'Required' error disappears."),
        ("Check the Required error clears when switching to Disable",
         f"{BRANCH} The 'Required' error is shown under the sessions page background drop zone.",
         "1. Select Disable.\n2. Click Save & Next.",
         "The error disappears and the branding is saved."),
        ("Check saving with Disable selected",
         f"{BRANCH} A portal has a sessions page background image saved; browser network tab is open.",
         "1. Select Disable.\n2. Click Save & Next.\n3. Inspect the branding request.",
         "The data carries sessionsPageBackgroundType=0, disableSessionBackgroundColorAndImage=true and sessionsPageBackgroundColor=null, and no sessionsPageBackgroundImage file is sent."),
        ("Check switching from Image to Disable and back keeps the image",
         f"{BRANCH} A portal has a sessions page background image saved.",
         "1. Select Disable.\n2. Select Image again before saving.",
         "The previously saved image is still previewed in the drop zone and can be saved without uploading it again."),
        ("Check a legacy colour portal can be switched to Image",
         f"{BRANCH} A portal saved before Color was removed has sessionsPageBackgroundType=1 and a colour stored; browser network tab is open.",
         "1. Open the Branding step.\n2. Select Image, upload a valid image and click Save & Next.\n3. Inspect the branding request.",
         "The request carries sessionsPageBackgroundType=2, the image file and sessionsPageBackgroundColor=null, so the stored colour is cleared."),
        ("Check a portal saved with a background colour opens as Disable",
         f"{BRANCH} A portal saved before Color was removed has sessionsPageBackgroundType=1 and a colour stored.",
         "1. Open the Branding step.",
         "Disable is selected; the colour is not shown anywhere and saving sends sessionsPageBackgroundType=0."),
        ("Check a portal with only a stored colour and no type opens as Disable",
         f"{BRANCH} A portal's branding has a sessionsPageBackgroundColor, no sessionsPageBackgroundType and no image.",
         "1. Open the Branding step.",
         "Disable is selected."),
        ("Check a saved image reopens with Image selected",
         f"{BRANCH} A portal has a sessions page background image saved.",
         "1. Reload and open the Branding step.",
         "Image is selected and the saved image is previewed with its name and size."),
        ("Check the disable flag reopens as Disable even with a stored image",
         f"{BRANCH} A portal's branding has no sessionsPageBackgroundType, disableSessionBackgroundColorAndImage=true and a sessionsPageBackgroundImage still stored.",
         "1. Open the Branding step.",
         "Disable is selected; the disable flag takes priority over the stored image."),
        ("Check an image with no saved type reopens as Image",
         f"{BRANCH} A portal's branding has a sessionsPageBackgroundImage, no sessionsPageBackgroundType and the disable flag false.",
         "1. Open the Branding step.",
         "Image is selected and the stored image is previewed."),
        ("Check an existing portal with no sessions background opens as Disable",
         f"{BRANCH} A portal saved before this feature, with no sessions background values.",
         "1. Open the Branding step.",
         "Disable is selected and saving keeps the portal without a sessions page background."),
        ("Check an unchanged sessions page background image is not re-uploaded",
         f"{BRANCH} A portal has a sessions page background image saved; browser network tab is open.",
         "1. Keep Image selected and change only a brand colour.\n2. Click Save & Next.",
         "No sessionsPageBackgroundImage file is sent, the data still carries sessionsPageBackgroundType=2, and the saved image stays in place."),
        ("Check a sessions page background image over 1 MB is rejected",
         f"{BRANCH} Image is selected under Sessions Page Background.",
         "1. Drop an image larger than 1 MB onto the drop zone.",
         "The toast 'The file you have upload exceeds the maximum size limit' is shown and no preview is added."),
        ("Check the selection is kept when returning to Branding before saving",
         f"{BRANCH} The Branding step is open.",
         "1. Select Image and upload a valid image.\n2. Move to the next step with Save & Next, then go back to Branding.",
         "Image is still selected with the uploaded image previewed."),
        ("Check the chosen sessions background shows on the portal",
         f"{BRANCH} The portal side runs branch session-bg-redesign.",
         "1. Save the sessions page background as Image, publish, and open a webcast page on the portal.\n2. Switch to Disable, save and reload the webcast page.",
         "The portal webcast page shows the image, then no background after switching to Disable."),
    ],

    ("Create Portal", "Branding", "Sessions Page Background", "UI"): [
        ("Check the sessions page background option group styling",
         f"{BRANCH} The Branding step is open.",
         "1. Inspect the Sessions Page Background field.",
         "The options render as a solid button group in the order Image, Disable, matching the login page background option group, and Dark mode sits below as its own field."),
        ("Check no colour field is shown under Sessions Page Background",
         f"{BRANCH} The Branding step is open.",
         "1. Select Image, then Disable.",
         "Neither option shows a colour picker or hex input under the option group."),
        ("Check the Required error styling",
         f"{BRANCH} The 'Required' error is shown for the sessions page background image.",
         "1. Inspect the message.",
         "'Required' is shown in the branding error style directly under the drop zone."),
    ],
}

# New title -> title it replaces in the same section. The sync updates the old case
# in place (keeping its ID and history) when the new title is not in TestRail yet.
RENAMES = {
    "Check the Color option is no longer offered": "Check selecting Color shows the colour picker",
    "Check the Required error clears when switching to Disable": "Check the Required error clears when switching option",
    "Check switching from Image to Disable and back keeps the image": "Check switching from Image to Color clears the stored image",
    "Check a legacy colour portal can be switched to Image": "Check switching from Color to Image clears the stored colour",
    "Check a portal saved with a background colour opens as Disable": "Check saving a sessions page background colour",
    "Check a portal with only a stored colour and no type opens as Disable": "Check a saved colour reopens with Color selected",
    "Check the disable flag reopens as Disable even with a stored image": "Check the disable flag reopens as Disable even with a stored colour",
    "Check no colour field is shown under Sessions Page Background": "Check the sessions page background colour field",
}
