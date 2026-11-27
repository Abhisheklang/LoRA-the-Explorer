# Builds train.jsonl and test.jsonl from templates.
#
# The split that matters here is not random. Every pattern below has its
# phrasings grouped into families, and the test set only ever uses families
# the training set never sees (mostly lazy typing and question forms). So
# the test score says something about unseen phrasing, not memorised wording.
#
# Run it again and you get the same files, the seed is fixed.

import json
import random
from pathlib import Path

rng = random.Random(42)

APPS = [
    "firefox", "chrome", "calculator", "notepad", "terminal", "spotify",
    "vlc", "file manager", "visual studio code", "settings", "camera",
    "calendar", "thunderbird", "libreoffice writer", "gimp", "zoom",
    "slack", "discord", "telegram", "photos",
]
BROWSERS = ["firefox", "chrome"]

QUERIES = [
    "weather in delhi", "weather in shimla tomorrow", "how to boil eggs",
    "python list comprehension tutorial", "best budget laptops 2026",
    "score of the cricket match", "flights from delhi to goa",
    "how tall is the eiffel tower", "recipe for banana bread",
    "stock price of infosys", "news about the moon mission",
    "translate hello to french", "distance from earth to mars",
    "cheap hotels in jaipur", "how to fix a leaking tap",
    "symptoms of vitamin d deficiency", "train timings from mumbai to pune",
    "meaning of serendipity", "who won the match yesterday",
    "exchange rate dollar to rupee", "best pizza places near me",
    "how to change a tyre", "git rebase tutorial", "yoga poses for back pain",
    "iphone 17 price in india", "monsoon forecast this week",
    "interstellar theme song", "lyrics of perfect by ed sheeran",
    "how many days till new year", "capital of iceland",
]

URLS = [
    "youtube.com", "github.com", "en.wikipedia.org", "bbc.com/news",
    "amazon.in", "stackoverflow.com", "reddit.com", "news.ycombinator.com",
    "gmail.com", "maps.google.com", "https://www.nytimes.com", "twitch.tv",
]

TARGETS = [
    "the save button", "the login button", "the first result",
    "the ok button", "the close icon", "the play button",
    "the settings gear", "the submit button", "the download link",
    "the profile picture", "the next page arrow", "the checkbox",
    "the search box", "the menu button",
]

NAMES = [
    "aarav", "priya", "rahul", "sneha", "kabir", "meera", "alex", "sara",
    "vikram", "ananya",
]

TEXTS = [
    "hello world", "meeting moved to 4 pm", "thanks a lot",
    "see you tomorrow", "the meeting is cancelled", "call me when you reach",
    "dinner at 8?", "dont forget the keys", "happy birthday {name}",
    "wish {name} a happy anniversary", "tell {name} i will be late",
    "buy milk and eggs", "chapter one", "this is a test",
    "the wifi password is on the fridge", "practice at 6 in the morning",
    "flight lands at 9 40", "rent is due on the 5th", "good luck {name}",
    "notes from todays call", "remember to water the plants",
]

# (what the person says, what goes in the plan)
KEY_WORDS = [
    ("enter", "enter"), ("the enter key", "enter"), ("escape", "escape"),
    ("esc", "escape"), ("tab", "tab"), ("space", "space"),
    ("spacebar", "space"), ("backspace", "backspace"), ("delete", "delete"),
    ("f5", "f5"), ("down arrow", "arrow_down"), ("up arrow", "arrow_up"),
    ("page down", "page_down"), ("page up", "page_up"),
]

FILE_SPOTS = ["~/", "~/Desktop/", "~/Documents/", "notes/", ""]
FILE_NAMES = [
    "notes", "shopping list", "meeting notes", "todo", "ideas",
    "chapter 3 draft", "invoice march", "resume", "budget 2026",
    "packing list", "journal", "story draft", "recipes", "expenses",
    "call log", "dream journal",
]
FILE_EXTS = [".txt", ".txt", ".md", ".csv"]

FOLDER_NAMES = [
    "photos 2026", "work stuff", "old files", "music", "backups",
    "receipts", "books", "games", "tax docs", "screenshots", "misc",
    "goa trip", "project files",
]

RENAME_PAIRS = [
    ("notes.txt", "notes final.txt"), ("img_2041.png", "goa trip.png"),
    ("draft.md", "draft v2.md"), ("resume old.pdf", "resume 2026.pdf"),
    ("song.mp3", "song final.mp3"), ("budget.xlsx", "budget april.xlsx"),
    ("untitled.txt", "ideas.txt"), ("photo1.jpg", "birthday photo.jpg"),
    ("report.docx", "report final.docx"), ("data.csv", "data cleaned.csv"),
    ("todo.txt", "todo done.txt"), ("script.py", "script backup.py"),
    ("letter.docx", "letter to landlord.docx"), ("scan.pdf", "id proof.pdf"),
]


def roughen(text):
    # nobody types like a manual. drop capitals and full stops sometimes
    if rng.random() < 0.22 and text:
        text = text[0].lower() + text[1:]
    if rng.random() < 0.3 and text.endswith("."):
        text = text[:-1]
    if rng.random() < 0.1:
        text += " thanks"
    return text


def make(split, templates, slots, plan):
    text = rng.choice(templates[split]).format(**slots)
    return roughen(text), plan


# --- single actions -------------------------------------------------------

def ex_open_app(split):
    app = rng.choice(APPS)
    templates = {
        "train": [
            "open {app}", "launch {app}", "start {app}", "open up {app}",
            "please open {app}", "can you open {app}", "fire up {app}",
            "i need {app} open", "go ahead and open {app}",
        ],
        "test": [
            "open {app} pls", "{app} please", "could you open {app}?",
            "{app}", "hey open {app} would you",
        ],
    }
    return make(split, templates, {"app": app},
                {"steps": [{"action": "open_app", "app": app}]})


def ex_close_app(split):
    app = rng.choice(APPS)
    templates = {
        "train": [
            "close {app}", "quit {app}", "exit {app}", "close down {app}",
            "please close {app}", "can you close {app}", "shut {app}",
            "i am done with {app}, close it",
        ],
        "test": [
            "close {app} pls", "could you close {app}?", "{app} off please",
            "hey close {app}",
        ],
    }
    return make(split, templates, {"app": app},
                {"steps": [{"action": "close_app", "app": app}]})


def ex_search_web(split):
    q = rng.choice(QUERIES)
    templates = {
        "train": [
            "search for {q}", "search the web for {q}", "look up {q}",
            "google {q}", "find {q} online", "search {q}",
            "please search for {q}", "can you look up {q}",
            "i want to know about {q}, search it", "look online for {q}",
        ],
        "test": [
            "{q} pls", "{q}", "could you search for {q}?",
            "hey google {q}", "search {q} quick",
        ],
    }
    return make(split, templates, {"q": q},
                {"steps": [{"action": "search_web", "query": q}]})


def ex_open_url(split):
    url = rng.choice(URLS)
    templates = {
        "train": [
            "open {url}", "go to {url}", "take me to {url}",
            "open up {url}", "please open {url}", "can you open {url}",
            "load {url}", "visit {url}",
        ],
        "test": [
            "{url} pls", "could you open {url}?", "{url}",
            "hey take me to {url}",
        ],
    }
    return make(split, templates, {"url": url},
                {"steps": [{"action": "open_url", "url": url}]})


def ex_click(split):
    target = rng.choice(TARGETS)
    templates = {
        "train": [
            "click {target}", "click on {target}", "press {target}",
            "please click {target}", "can you click {target}",
            "go ahead and click {target}", "tap {target}",
        ],
        "test": [
            "click {target} pls", "could you click {target}?",
            "{target}, click it", "hey click {target}",
        ],
    }
    return make(split, templates, {"target": target},
                {"steps": [{"action": "click", "target": target}]})


def ex_type_text(split):
    raw = rng.choice(TEXTS)
    text = raw.format(name=rng.choice(NAMES)) if "{name}" in raw else raw
    templates = {
        "train": [
            "type {text}", "type out {text}", "write {text}",
            "please type {text}", "can you type {text}",
            "type this: {text}", "put {text} in there",
        ],
        "test": [
            "type {text} pls", "could you type {text}?", "type: {text}",
            "hey write {text} for me",
        ],
    }
    return make(split, templates, {"text": text},
                {"steps": [{"action": "type_text", "text": text}]})


def ex_press_key(split):
    word, key = rng.choice(KEY_WORDS)
    templates = {
        "train": [
            "press {word}", "hit {word}", "press the {word}",
            "please press {word}", "can you press {word}",
            "go ahead, press {word}",
        ],
        "test": [
            "press {word} pls", "could you hit {word}?", "{word}",
            "hey press {word}",
        ],
    }
    return make(split, templates, {"word": word},
                {"steps": [{"action": "press_key", "key": key}]})


# hotkey is written out longhand because the natural phrasings ("copy this")
# and the literal ones ("press ctrl+c") both have to land on the same plan
HOTKEYS = [
    (["ctrl", "c"], {
        "train": ["copy this", "copy that", "copy the selected text",
                  "press ctrl+c", "press ctrl and c", "please copy this"],
        "test": ["copy pls", "could you copy this?", "ctrl+c",
                 "hey copy this for me"],
    }),
    (["ctrl", "v"], {
        "train": ["paste it", "paste here", "paste the copied text",
                  "press ctrl+v", "press ctrl and v", "please paste it here"],
        "test": ["paste pls", "could you paste that?", "ctrl+v",
                 "hey paste it"],
    }),
    (["ctrl", "s"], {
        "train": ["save this", "save the file", "press ctrl+s",
                  "press ctrl and s", "please save it"],
        "test": ["save pls", "could you save this?", "ctrl+s",
                 "hey save this file"],
    }),
    (["ctrl", "z"], {
        "train": ["undo that", "undo the last thing", "press ctrl+z",
                  "press ctrl and z", "please undo that"],
        "test": ["undo pls", "could you undo that?", "ctrl+z", "hey undo it"],
    }),
    (["ctrl", "a"], {
        "train": ["select all", "select everything", "press ctrl+a",
                  "press ctrl and a", "please select all of it"],
        "test": ["select all pls", "could you select everything?", "ctrl+a"],
    }),
    (["ctrl", "f"], {
        "train": ["find on this page", "open find", "press ctrl+f",
                  "press ctrl and f", "search within the page"],
        "test": ["find pls", "could you open find?", "ctrl+f"],
    }),
    (["ctrl", "t"], {
        "train": ["open a new tab", "new tab", "press ctrl+t",
                  "press ctrl and t", "please open a new tab"],
        "test": ["new tab pls", "could you open a new tab?", "ctrl+t"],
    }),
    (["ctrl", "w"], {
        "train": ["close this tab", "close the tab", "press ctrl+w",
                  "press ctrl and w", "please close this tab"],
        "test": ["close tab pls", "could you close this tab?", "ctrl+w"],
    }),
]


def ex_hotkey(split):
    keys, templates = rng.choice(HOTKEYS)
    text = rng.choice(templates[split])
    return roughen(text), {"steps": [{"action": "hotkey", "keys": keys}]}


def ex_scroll(split):
    direction = rng.choice(["up", "down"])
    if direction == "down":
        templates = {
            "train": ["scroll down", "scroll down a bit", "scroll the page down",
                      "please scroll down", "can you scroll down",
                      "scroll to the bottom", "keep scrolling down",
                      "scroll down more", "go down the page",
                      "move the page down", "scroll down the page",
                      "take me to the bottom of the page"],
            "test": ["scroll down pls", "could you scroll down?",
                     "down a bit", "hey scroll down", "scroll down quick",
                     "bottom of the page pls"],
        }
    else:
        templates = {
            "train": ["scroll up", "scroll up a bit", "scroll the page up",
                      "please scroll up", "can you scroll up",
                      "scroll back up", "keep scrolling up", "scroll up more",
                      "go up the page", "move the page up",
                      "take me back to the top", "scroll to the top"],
            "test": ["scroll up pls", "could you scroll up?", "up a bit",
                     "hey scroll up", "scroll up quick", "top of the page pls"],
        }
    text = rng.choice(templates[split])
    return roughen(text), {"steps": [{"action": "scroll", "direction": direction}]}


def file_path():
    return rng.choice(FILE_SPOTS) + rng.choice(FILE_NAMES) + rng.choice(FILE_EXTS)


def ex_create_file(split):
    path = file_path()
    templates = {
        "train": [
            "create a file called {path}", "make a new file {path}",
            "create {path}", "please create a file {path}",
            "can you create a file called {path}", "make a file named {path}",
            "i need a file called {path}",
        ],
        "test": [
            "make {path} pls", "could you create a file called {path}?",
            "{path}, create it", "hey make a file {path}",
        ],
    }
    return make(split, templates, {"path": path},
                {"steps": [{"action": "create_file", "path": path}]})


def ex_create_folder(split):
    path = rng.choice(FILE_SPOTS) + rng.choice(FOLDER_NAMES)
    templates = {
        "train": [
            "create a folder called {path}", "make a new folder {path}",
            "create folder {path}", "please make a folder {path}",
            "can you create a folder named {path}", "make a directory {path}",
        ],
        "test": [
            "make folder {path} pls", "could you create a folder {path}?",
            "{path}, make it a folder", "hey new folder {path}",
        ],
    }
    return make(split, templates, {"path": path},
                {"steps": [{"action": "create_folder", "path": path}]})


def ex_rename_file(split):
    old, new = rng.choice(RENAME_PAIRS)
    templates = {
        "train": [
            "rename {old} to {new}", "rename the file {old} to {new}",
            "please rename {old} to {new}", "can you rename {old} to {new}",
            "change the name of {old} to {new}",
        ],
        "test": [
            "rename {old} to {new} pls", "could you rename {old} to {new}?",
            "{old} becomes {new}", "hey rename {old}, call it {new}",
        ],
    }
    return make(split, templates, {"old": old, "new": new},
                {"steps": [{"action": "rename_file", "from": old, "to": new}]})


def ex_take_screenshot(split):
    templates = {
        "train": [
            "take a screenshot", "grab a screenshot", "screenshot this",
            "capture the screen", "take a picture of the screen",
            "please take a screenshot", "can you take a screenshot",
            "take a screenshot of this", "snap the screen",
            "take a snap of the screen", "screenshot the page",
            "get me a screenshot", "i need a screenshot of this page",
            "save a screenshot",
        ],
        "test": [
            "screenshot pls", "could you take a screenshot?", "screenshot",
            "hey screenshot this",
        ],
    }
    text = rng.choice(templates[split])
    return roughen(text), {"steps": [{"action": "take_screenshot"}]}


def ex_get_time(split):
    templates = {
        "train": [
            "what time is it", "tell me the time", "current time",
            "what is the time", "please tell me the time",
            "do you know the time", "time right now", "check the time",
            "give me the current time", "what time is it right now",
            "time now please", "have you got the time",
        ],
        "test": [
            "time pls", "could you tell me the time?", "hey what time is it",
            "the time?",
        ],
    }
    text = rng.choice(templates[split])
    return roughen(text), {"steps": [{"action": "get_time"}]}


def ex_get_date(split):
    templates = {
        "train": [
            "what is today's date", "tell me today's date", "what day is it today",
            "what is the date today", "please tell me the date",
            "today's date", "what date is it", "check today's date",
            "give me the date", "date today", "what is the date",
            "tell me the date please",
        ],
        "test": [
            "date pls", "could you tell me today's date?",
            "hey what is the date", "the date?",
        ],
    }
    text = rng.choice(templates[split])
    return roughen(text), {"steps": [{"action": "get_date"}]}


# --- multi step plans -----------------------------------------------------

def ex_browser_search(split):
    browser, q = rng.choice(BROWSERS), rng.choice(QUERIES)
    templates = {
        "train": [
            "open {browser} and search for {q}",
            "open {browser} and look up {q}",
            "open {browser} then search for {q}",
            "please open {browser} and search for {q}",
            "can you open {browser} and google {q}",
            "open {browser}, i want to search for {q}",
        ],
        "test": [
            "open {browser} and search {q} pls",
            "could you open {browser} and look up {q}?",
            "hey open {browser} and google {q}",
        ],
    }
    plan = {"steps": [{"action": "open_app", "app": browser},
                      {"action": "search_web", "query": q}]}
    return make(split, templates, {"browser": browser, "q": q}, plan)


def ex_browser_url(split):
    browser, url = rng.choice(BROWSERS), rng.choice(URLS)
    templates = {
        "train": [
            "open {browser} and go to {url}",
            "open {browser} and open {url}",
            "please open {browser} and take me to {url}",
            "can you open {browser} and load {url}",
        ],
        "test": [
            "open {browser}, {url} pls",
            "could you open {browser} and go to {url}?",
            "hey open {browser} and open {url}",
        ],
    }
    plan = {"steps": [{"action": "open_app", "app": browser},
                      {"action": "open_url", "url": url}]}
    return make(split, templates, {"browser": browser, "url": url}, plan)


def ex_file_write(split):
    path = file_path()
    raw = rng.choice(TEXTS)
    text = raw.format(name=rng.choice(NAMES)) if "{name}" in raw else raw
    templates = {
        "train": [
            "create a file {path} and write {text} in it",
            "make a file called {path} and put {text} in it",
            "please create {path} and type {text} into it",
            "can you make a file {path} with {text} written in it",
        ],
        "test": [
            "make {path} and write {text} pls",
            "could you create {path} and write {text} in it?",
            "hey new file {path}, write {text} in it",
        ],
    }
    plan = {"steps": [{"action": "create_file", "path": path},
                      {"action": "type_text", "text": text}]}
    return make(split, templates, {"path": path, "text": text}, plan)


def ex_editor_type(split):
    app = rng.choice(["notepad", "text editor", "libreoffice writer"])
    raw = rng.choice(TEXTS)
    text = raw.format(name=rng.choice(NAMES)) if "{name}" in raw else raw
    templates = {
        "train": [
            "open {app} and type {text}",
            "open {app} and write {text}",
            "please open {app} and type {text} in it",
            "can you open {app} and write down {text}",
        ],
        "test": [
            "open {app} and type {text} pls",
            "could you open {app} and write {text}?",
            "hey open {app}, type {text}",
        ],
    }
    plan = {"steps": [{"action": "open_app", "app": app},
                      {"action": "type_text", "text": text}]}
    return make(split, templates, {"app": app, "text": text}, plan)


def ex_browser_search_click(split):
    browser, q = rng.choice(BROWSERS), rng.choice(QUERIES)
    templates = {
        "train": [
            "open {browser}, search for {q} and click the first result",
            "open {browser} and search for {q}, then open the first result",
            "please open {browser}, look up {q} and click the first result",
        ],
        "test": [
            "open {browser} and google {q}, first result pls",
            "could you open {browser}, search {q} and open the first result?",
        ],
    }
    plan = {"steps": [{"action": "open_app", "app": browser},
                      {"action": "search_web", "query": q},
                      {"action": "click", "target": "the first result"}]}
    return make(split, templates, {"browser": browser, "q": q}, plan)


BUILDERS = [
    (ex_open_app, 165), (ex_close_app, 110), (ex_search_web, 300),
    (ex_open_url, 90), (ex_click, 100), (ex_type_text, 185),
    (ex_press_key, 70), (ex_hotkey, 60), (ex_scroll, 50),
    (ex_create_file, 215), (ex_create_folder, 135), (ex_rename_file, 70),
    (ex_take_screenshot, 40), (ex_get_time, 35), (ex_get_date, 35),
    (ex_browser_search, 195), (ex_browser_url, 80), (ex_file_write, 110),
    (ex_editor_type, 60), (ex_browser_search_click, 70),
]

TEST_SHARE = 0.15


def build(builder, split, want, banned):
    got, seen = [], set()
    tries = 0
    while len(got) < want and tries < want * 60:
        tries += 1
        instruction, plan = builder(split)
        if instruction in seen or instruction in banned:
            continue
        seen.add(instruction)
        got.append({"instruction": instruction, "plan": plan})
    return got


def main():
    here = Path(__file__).resolve().parent
    train, test = [], []
    for builder, train_want in BUILDERS:
        rows = build(builder, "train", train_want, banned=set())
        train += rows
        test += build(builder, "test", round(train_want * TEST_SHARE),
                      banned={r["instruction"] for r in train})
    rng.shuffle(train)
    rng.shuffle(test)
    for name, rows in (("train.jsonl", train), ("test.jsonl", test)):
        with open(here / name, "w") as f:
            for row in rows:
                f.write(json.dumps(row) + "\n")
        print(name, len(rows))


if __name__ == "__main__":
    main()
