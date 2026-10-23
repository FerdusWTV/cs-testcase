"""Admin Panel cases for the per-language webcast title (Connect Studio, suite 7).

Source: wtv.sharestudio2.0 develop, bc7ecb40 (PR #968 session-title-lang).
WebcastDetails on a custom-event portal (or a session opened with
isNewSession=true) edits the title per session language and saves
`languageBasedTitle` ({en: 'Title', de: 'Titel'}) alongside `title`, which carries
the default language's title. Only the default language's title is required;
blank languages are dropped. Default (non custom-event) webcasts keep the single
'webcastTitle' field.

Run `sync_admin_updates.py --cases webcast_title_language_cases`.
"""

SUITE_ID = 7

CUSTOM = ("A custom-event portal has a session with default language English and "
          "additional language German; its Webcast Details tab is open.")

# Section path (tuple, top level first) -> [(title, preconditions, steps, expected)]
CASES = {

    ("Create Portal", "Sessions", "Manage Webcast", "Webcast Title Language", "Functional"): [
        ("Check the title language selector is shown for a multi-language session",
         CUSTOM,
         "1. Look at the 'Webcast title' row.",
         "A language dropdown is shown beside the title input listing English and German, with English (the default language) selected."),
        ("Check no title language selector for a single-language session",
         "A custom-event portal has a session with only a default language; its Webcast Details tab is open.",
         "1. Look at the 'Webcast title' row.",
         "Only the title input is shown, with no language dropdown."),
        ("Check no title language selector on a default webcast",
         "A portal without custom events has a webcast with more than one language; its Webcast Details tab is open.",
         "1. Look at the 'Webcast title' row.",
         "Only the single title input is shown and saving works as before, sending 'title' without languageBasedTitle."),
        ("Check the default language title is prefilled from the saved title",
         f"{CUSTOM} The session was saved before this feature, so it has a 'title' but no languageBasedTitle.",
         "1. Look at the title input with English selected.\n2. Switch to German.",
         "English shows the existing session title; German shows an empty input."),
        ("Check saved language titles are shown per language",
         f"{CUSTOM} The session has languageBasedTitle {{en: 'Town Hall', de: 'Betriebsversammlung'}} saved.",
         "1. Look at the title with English selected.\n2. Switch to German.",
         "English shows 'Town Hall' and German shows 'Betriebsversammlung'."),
        ("Check saving titles in several languages",
         f"{CUSTOM} Browser network tab is open.",
         "1. Enter 'Town Hall' for English.\n2. Switch to German and enter 'Betriebsversammlung'.\n3. Save and inspect the /session/<id>/update request.",
         "The data carries languageBasedTitle {en: 'Town Hall', de: 'Betriebsversammlung'} and title='Town Hall', and the toast 'Webcast Details updated successfully' is shown."),
        ("Check a title typed in one language is kept when switching language",
         CUSTOM,
         "1. Enter 'Town Hall' for English.\n2. Switch to German, enter 'Betriebsversammlung'.\n3. Switch back to English.",
         "English still shows 'Town Hall' and German keeps 'Betriebsversammlung' when selected again, before saving."),
        ("Check the default language title is required",
         CUSTOM,
         "1. Clear the English title.\n2. Enter a German title.\n3. Save.",
         "Nothing is saved and 'English title is required' is shown under the title row."),
        ("Check the default title error stays visible while another language is selected",
         f"{CUSTOM} The English title is empty.",
         "1. Switch the title language to German.\n2. Save.",
         "'English title is required' is still shown under the title row while German is selected."),
        ("Check the required message for a single-language session",
         "A custom-event portal has a session with only a default language; its Webcast Details tab is open.",
         "1. Clear the title.\n2. Save.",
         "Nothing is saved and 'Required' is shown under the title."),
        ("Check an additional language title is optional",
         f"{CUSTOM} Browser network tab is open.",
         "1. Enter an English title and leave German empty.\n2. Save and inspect the update request.",
         "The session is saved and languageBasedTitle contains only the 'en' entry; no blank 'de' entry is sent."),
        ("Check whitespace-only titles are not saved",
         f"{CUSTOM} Browser network tab is open.",
         "1. Enter '  Town Hall  ' for English and only spaces for German.\n2. Save and inspect the update request.",
         "English is sent trimmed as 'Town Hall' and German is left out of languageBasedTitle."),
        ("Check a title of only spaces in the default language is rejected",
         CUSTOM,
         "1. Enter only spaces as the English title.\n2. Save.",
         "Nothing is saved and 'English title is required' is shown."),
        ("Check the saved titles are reloaded after saving",
         f"{CUSTOM} Titles were saved for English and German.",
         "1. Reload the page and open Webcast Details.\n2. Switch between English and German.",
         "Each language shows the title saved for it."),
        ("Check a new session flow uses per-language titles",
         "A portal without custom events; a session is opened with isNewSession=true and has more than one language.",
         "1. Open Webcast Details.\n2. Enter titles per language and save.",
         "The language dropdown is shown and the update request carries languageBasedTitle together with the chosen webcastType."),
        ("Check the portal shows the title in the viewer's language",
         f"{CUSTOM} Titles were saved for English and German.",
         "1. Open the portal sessions list and the session's webcast page in English.\n2. Switch the portal language to German.",
         "The session card and webcast page show 'Betriebsversammlung' in German and the English title in English."),
    ],

    ("Create Portal", "Sessions", "Manage Webcast", "Webcast Title Language", "UI"): [
        ("Check the title language dropdown layout",
         CUSTOM,
         "1. Inspect the 'Webcast title' row.",
         "The title input fills the row and the language dropdown sits to its right at a fixed width, aligned to the top of the input, with placeholder 'Select Language' when empty."),
        ("Check language names in the title dropdown",
         CUSTOM,
         "1. Open the title language dropdown.",
         "Languages are listed by name (e.g. 'English', 'German'), default language first, not by code."),
        ("Check the required error position",
         f"{CUSTOM} The English title is empty and Save was clicked.",
         "1. Inspect the error.",
         "The red error text is shown directly under the title row."),
    ],
}
