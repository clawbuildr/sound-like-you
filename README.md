# Sound like you

A free skill for [Claude](https://claude.ai) that takes the signs of AI writing out of a text and puts your voice in. Paste an email, a post or a proposal, plus two things you wrote yourself. It marks the signs, rewrites those lines the way you write, and tells you why each one changed.

**[Download sound-like-you.zip](https://github.com/clawbuildr/sound-like-you/raw/main/sound-like-you.zip)**

## Example

| Before | After | Why |
| --- | --- | --- |
| Let's delve into your new kitchen. | About your new kitchen. | You never say "delve". |
| It's not just a room, it's a statement. | You'll use this room every day. | Say what it is, not what it isn't. |
| We are fast, friendly and reliable. | We're quick, and we call back. | Three in a row sounds like a slogan. |
| This call serves as a pivotal first step. | This call is the first step. | "Is" does the job. |

A made-up text, with two made-up emails as the voice.

## Setup

### In Claude (web or desktop app)

1. [Download the zip](https://github.com/clawbuildr/sound-like-you/raw/main/sound-like-you.zip). Do not unpack it. (GitHub's green **Code** button gives you the whole project instead of the skill.)
2. In Claude, open **Settings**, then **Capabilities**, and switch on code execution and file creation.
3. Open **Plugins** in the sidebar, choose **Add**, then **Upload plugin**, and pick the zip. If your sidebar says **Customize** instead: **Customize**, **Skills**, **+**, **Create skill**, **Upload a skill**.
4. Start a new chat and use one of the lines under Usage.

On a Team or Enterprise plan, an admin may have to switch on skills first. Steps checked on 25 December 2026 against [Claude's help page](https://support.claude.com/en/articles/12512180-use-skills-in-claude).

### In Claude Code

```bash
git clone https://github.com/clawbuildr/sound-like-you ~/.claude/skills/sound-like-you
```

Then type `/sound-like-you`.

## Usage

Say one of these:

- "Use sound-like-you on this text. Here are two of my own."
- "This proposal sounds like ChatGPT. Make it sound like me."

## Good to know

- **It cannot tell whether a text was written by AI,** and nobody should use it for that. People use all of these signs too.
- **It does not promise to pass an AI detector.** It is for texts that are yours to send.
- **Facts stay as they are.** Where a line needs a real detail, you get [brackets] to fill in.
- **Any language.** The script that finds signs is for English. In other languages Claude reads the text itself.
- **Your data.** The skill sends nothing to ClawBuildr. What you paste or upload goes to Claude under the terms of your own account. Claude can be wrong, so check before you send.

## Architecture

```
SKILL.md                the instructions Claude follows
references/             background it reads when needed
scripts/find_signs.py   finds the signs that can be counted
sound-like-you.zip      the skill, ready to upload
sound-like-you.skill    the same file under another name
tests/, tools/          checks, and the script that packs the download
```

The script uses only the Python standard library, opens no network connection and writes only the file you name. After a change, run:

```bash
python3 tools/package.py
python3 -m unittest discover tests
```

## Credits

The list of signs is based on [Signs of AI writing](https://en.wikipedia.org/wiki/Wikipedia:Signs_of_AI_writing) by Wikipedia editors, described in our own words. That list (`references/signs.md` and the word lists in `scripts/find_signs.py`) is CC BY-SA 4.0 like its source. Everything else is MIT.

Claude is a product of Anthropic, which has no part in this project.

MIT licence, see [LICENSE](LICENSE). The list of signs is the one exception, as said above. Questions: info@clawbuildr.com

## More free skills

- [company-map](https://github.com/clawbuildr/company-map): your recurring tasks on one page, marked for what Claude can do
- [spin-questions](https://github.com/clawbuildr/spin-questions): questions for your next sales call, and a review afterwards
- [post-planner](https://github.com/clawbuildr/post-planner): next month's posts, planned from your own best ones
- [get-found](https://github.com/clawbuildr/get-found): does AI name your business, and what to fix

These skills each do one job. Connecting the tools and data of a whole company is what we do at [clawbuildr.com](https://clawbuildr.com).
