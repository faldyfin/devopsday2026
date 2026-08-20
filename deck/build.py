#!/usr/bin/env python3
"""Emits one .dc.html artboard per slide, on the official Aliz brand tokens
from Aliz_Brand_Guidelines.pdf. Edit this file, re-run, re-seed."""
import json, os

W, H = 1280, 720

# ── Aliz brand tokens (from Aliz_Brand_Guidelines.pdf) ──────────────
BLUE, BLUE_2   = "#04384D", "#054B60"
SAGE, SAGE_DK  = "#7DA38C", "#5B8471"
MINT, MINT_PL  = "#D4F4E6", "#BED3CA"
YELLOW, CORAL  = "#F8D100", "#EF795E"
PEACH          = "#FFBC7E"
OFFWHITE, GREY_LT, SAND, GREY = "#FAF7F7", "#F2F2F2", "#EEE8DB", "#828282"

SHELL = """<!doctype html>
<html>
<head>
  <meta charset="utf-8">
  <script src="./support.js"></script>
</head>
<body>
<x-dc>
<helmet>
  <link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Lato:wght@400;700;900&family=Onest:wght@400;500;600&family=JetBrains+Mono:wght@400;700&display=swap">
  <style>
    body { margin: 0; }
    a { color: @@LINK@@; text-decoration: none; }
    a:hover { color: @@LINKH@@; }
    * { box-sizing: border-box; }
  </style>
</helmet>
<div style="width: @@W@@px; height: @@H@@px; background: @@BG@@; position: relative; overflow: hidden; font-family: Onest, 'Helvetica Neue', Arial, sans-serif;">
@@BODY@@
@@LOGO@@
</div>
</x-dc>
<script data-dc-script data-props='{}'>
class Component extends DCLogic {
  renderVals() { return {}; }
}
</script>
</body>
</html>
"""

def foot(dark, n):
    col = MINT_PL if dark else GREY
    return ('<div style="position: absolute; bottom: 34px; left: 72px; right: 72px; display: flex; '
            'justify-content: space-between; align-items: baseline; font-family: Lato, Arial, sans-serif; '
            'font-size: 12px; font-weight: 700; letter-spacing: 0.14em; text-transform: uppercase; color: '
            + col + ';"><span>Taming the AI &middot; DevOpsDays Jakarta 2026</span>'
            '<span style="font-variant-numeric: tabular-nums;">' + str(n).zfill(2) + '</span></div>')

def shell(body, n, dark=True, bg=None):
    return (SHELL.replace("@@W@@", str(W)).replace("@@H@@", str(H))
            .replace("@@BG@@", bg or (BLUE if dark else OFFWHITE))
            .replace("@@LINK@@", MINT if dark else BLUE_2)
            .replace("@@LINKH@@", YELLOW if dark else SAGE_DK)
            .replace("@@LOGO@@", foot(dark, n))
            .replace("@@BODY@@", body))

def H1(t, dark=True, size=54):
    return ('<h1 style="margin: 0; font-family: Lato, Arial, sans-serif; font-weight: 900; font-size: '
            + str(size) + 'px; line-height: 1.06; letter-spacing: -0.02em; color: '
            + (OFFWHITE if dark else BLUE) + '; text-wrap: balance; max-width: 20ch;">' + t + '</h1>')

def SUB(t, dark=True):
    return ('<p style="margin: 14px 0 0; font-size: 21px; line-height: 1.45; color: '
            + (MINT if dark else SAGE_DK) + '; max-width: 46ch; font-weight: 500;">' + t + '</p>')

def BODY(t, dark=True, mw="52ch"):
    return ('<p style="margin: 0; font-size: 18px; line-height: 1.62; color: '
            + (MINT_PL if dark else "#3B4A50") + '; max-width: ' + mw + ';">' + t + '</p>')

def LABEL(t, col):
    return ('<div style="font-family: Lato, Arial, sans-serif; font-size: 12px; font-weight: 700; '
            'letter-spacing: 0.15em; text-transform: uppercase; color: ' + col + '; margin-bottom: 7px;">'
            + t + '</div>')

def MONO(lines, dark=True, size=17):
    bg = BLUE_2 if dark else "#FFFFFF"
    bd = "#0A5E75" if dark else MINT_PL
    return ('<pre style="margin: 0; padding: 20px 22px; background: ' + bg + '; border: 1px solid ' + bd
            + '; border-radius: 6px; font-family: \'JetBrains Mono\', ui-monospace, monospace; font-size: '
            + str(size) + 'px; line-height: 1.66; color: ' + (OFFWHITE if dark else BLUE)
            + '; overflow: hidden; white-space: pre;">' + lines + '</pre>')

def PAD(inner, top=140):
    return ('<div style="position: absolute; left: 72px; right: 72px; top: ' + str(top)
            + 'px; bottom: 84px;">' + inner + '</div>')

def m(s, col):  # emphasise inside a mono block
    return '<span style="color: ' + col + '; font-weight: 700;">' + s + '</span>'

SLIDES = {}

# ── 01 cover ───────────────────────────────────────────────────────
SLIDES["Main"] = shell(
    '<div style="position: absolute; left: 72px; right: 72px; top: 176px;">'
    + LABEL("DevOpsDays Jakarta 2026", MINT)
    + '<h1 style="margin: 6px 0 0; font-family: Lato, Arial, sans-serif; font-weight: 900; font-size: 96px; '
      'line-height: 0.98; letter-spacing: -0.03em; color: ' + OFFWHITE + ';">Taming<br>the AI</h1>'
    + '<div style="width: 84px; height: 5px; background: ' + YELLOW + '; margin: 30px 0 24px;"></div>'
    + '<p style="margin: 0; font-size: 25px; line-height: 1.4; color: ' + MINT + '; max-width: 30ch; '
      'font-weight: 500;">How spec-driven development prevents code hallucinations</p>'
    + '<p style="margin: 34px 0 0; font-size: 17px; color: ' + MINT_PL + ';">Faldy Findraddy &middot; Aliz</p>'
    + '</div>', 1)

# ── 02 contents ────────────────────────────────────────────────────
def toc_row(n, t, last=False):
    bd = "" if last else "border-bottom: 1px solid #0A5E75; "
    return ('<div style="display: flex; align-items: baseline; gap: 26px; padding: 17px 0; ' + bd + '">'
            '<span style="font-family: Lato, Arial, sans-serif; font-weight: 900; font-size: 26px; color: '
            + SAGE + '; font-variant-numeric: tabular-nums; min-width: 44px;">' + n + '</span>'
            '<span style="font-family: Lato, Arial, sans-serif; font-weight: 700; font-size: 27px; color: '
            + OFFWHITE + ';">' + t + '</span></div>')

SLIDES["Contents"] = shell(
    PAD(H1("What we&rsquo;ll cover", size=44)
        + '<div style="margin-top: 26px;">'
        + toc_row("01", "Why models invent things")
        + toc_row("02", "Specs as Infrastructure as Code")
        + toc_row("03", "Making the gate real")
        + toc_row("04", "What it costs, and when not to", last=True)
        + '</div>', top=112), 2)

# ── dividers ───────────────────────────────────────────────────────
def divider(num, title, n):
    return shell(
        '<div style="position: absolute; left: 72px; top: 196px; right: 72px;">'
        '<div style="font-family: Lato, Arial, sans-serif; font-weight: 900; font-size: 190px; '
        'line-height: 0.82; color: ' + SAGE_DK + '; letter-spacing: -0.04em;">' + num + '</div>'
        + '<div style="width: 84px; height: 5px; background: ' + YELLOW + '; margin: 26px 0 22px;"></div>'
        + '<h1 style="margin: 0; font-family: Lato, Arial, sans-serif; font-weight: 900; font-size: 58px; '
          'line-height: 1.04; letter-spacing: -0.022em; color: ' + OFFWHITE + '; max-width: 24ch;">'
        + title + '</h1></div>', n)

SLIDES["Divider01"] = divider("01", "Why models invent things", 3)
SLIDES["Divider02"] = divider("02", "Specs as Infrastructure as Code", 8)
SLIDES["Divider03"] = divider("03", "Making the gate real", 12)
SLIDES["Divider04"] = divider("04", "What it costs, and when not to", 17)

# ── 04 the bait ────────────────────────────────────────────────────
SLIDES["TheBait"] = shell(
    PAD(H1("One prompt. No spec.", dark=False, size=58)
        + '<div style="margin-top: 30px; max-width: 40ch;">'
        + MONO('<span style="color: ' + SAGE_DK + ';">&gt;</span> Add a deployment gate check\n  to this service.', dark=False, size=22)
        + '</div>'
        + '<p style="margin: 30px 0 0; font-size: 19px; line-height: 1.6; color: #3B4A50; max-width: 50ch;">'
          'Three company-specific rules the model has never seen. What comes back reviews perfectly well.</p>',
        top=132), 4, dark=False)

# ── 05 bug vs hallucination ────────────────────────────────────────
def two_col(a_lbl, a_col, a_body, b_lbl, b_col, b_body, dark=True):
    def col(l, c, b):
        return ('<div style="flex: 1 1 0; border-top: 4px solid ' + c + '; padding-top: 18px;">'
                + LABEL(l, c) + BODY(b, dark, mw="30ch") + '</div>')
    return ('<div style="display: flex; gap: 56px; margin-top: 34px;">'
            + col(a_lbl, a_col, a_body) + col(b_lbl, b_col, b_body) + '</div>')

SLIDES["NotABug"] = shell(
    PAD(H1("A hallucination is not a bug", size=52)
        + two_col("A bug", SAGE,
                  "Tries to do the right thing and fails. It announces itself &mdash; the test goes red, the build breaks.",
                  "A hallucination", CORAL,
                  "Confidently references something that was never there. Syntactically perfect, consistent with your codebase, and it reviews well.")
        + '<p style="margin: 40px 0 0; font-family: Lato, Arial, sans-serif; font-weight: 700; font-size: 27px; '
          'color: ' + YELLOW + ';">It passes the eyeball test. That is what makes it expensive.</p>', top=118), 5)

# ── 06 four causes ─────────────────────────────────────────────────
def steps(items, dark=True):
    out = '<div style="display: grid; grid-template-columns: repeat(2, minmax(0, 1fr)); gap: 26px 52px; margin-top: 28px;">'
    for i, (lbl, body) in enumerate(items):
        c = [SAGE, MINT, PEACH, CORAL][i % 4]
        out += ('<div style="border-left: 3px solid ' + c + '; padding-left: 18px;">'
                + LABEL(str(i + 1) + " &middot; " + lbl, c)
                + BODY(body, dark, mw="34ch") + '</div>')
    return out + '</div>'

SLIDES["FourCauses"] = shell(
    PAD(H1("Recalling and inventing are the same operation", size=44)
        + SUB("From the model&rsquo;s side there is no difference. Both produce the most plausible next token.")
        + steps([
            ("No ground truth in reach", "Your private conventions are not in the weights, so it falls back on public priors."),
            ("Context eviction", "Constraints stated at turn one are gone by turn thirty. Compaction is lossy, in ways you do not choose."),
            ("Ambiguity forces a guess", "When the requirement does not specify, something has to be picked. A guess and a fact look identical."),
            ("Fluency is rewarded", "&ldquo;I don&rsquo;t know your codebase&rdquo; scores worse than a confident wrong answer."),
        ]), top=104), 6)

# ── 07 durability ──────────────────────────────────────────────────
SLIDES["Durability"] = shell(
    PAD(H1("Detail is not the problem. Durability is.", dark=False, size=46)
        + '<div style="margin-top: 26px;">'
        + MONO(
            "                         A prompt    A spec file\n"
            "Survives the session       " + m("no", CORAL) + "        yes, it&rsquo;s a file\n"
            "Reviewable by the team     " + m("no", CORAL) + "        yes, a diff in a PR\n"
            "Versioned, with history    " + m("no", CORAL) + "        yes, git\n"
            "Checkable by CI            " + m("no", CORAL) + "        yes, openspec validate\n"
            "Portable across models     rewrite   same file, any agent\n"
            "Accumulates over time      " + m("no", CORAL) + "        the specs directory grows\n"
            "Has an owner               " + m("no", CORAL) + "        yes, CODEOWNERS",
            dark=False, size=16)
        + '</div>', top=118), 7, dark=False)

# ── 09 vocabulary ──────────────────────────────────────────────────
def three_col(cols, dark=True):
    out = '<div style="display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 40px; margin-top: 34px;">'
    for i, (lbl, body) in enumerate(cols):
        c = [MINT, SAGE, PEACH][i % 3]
        out += ('<div style="border-top: 4px solid ' + c + '; padding-top: 18px;">'
                + LABEL(lbl, c) + BODY(body, dark, mw="26ch") + '</div>')
    return out + '</div>'

SLIDES["Vocabulary"] = shell(
    PAD(H1("Three words worth learning", size=50)
        + three_col([
            ("specs/", "Current truth. What the system does <em>now</em> &mdash; requirements in SHALL/MUST, each with at least one WHEN/THEN scenario."),
            ("changes/", "A proposed delta. Proposal, design, tasks and spec changes marked ADDED, MODIFIED, REMOVED. Reviewed before code exists."),
            ("archive/", "Applied history. On archive the delta folds into <em>specs/</em> and the change moves aside."),
        ]), top=118), 9)

# ── 10 the mapping ─────────────────────────────────────────────────
SLIDES["Mapping"] = shell(
    PAD(H1("Your specs directory is the state file for your application&rsquo;s behaviour", dark=False, size=40)
        + '<div style="margin-top: 26px;">'
        + MONO(
            m("Terraform", SAGE_DK) + "                 " + m("OpenSpec", BLUE) + "\n"
            "&mdash;\n"
            ".tf files                 changes/&lt;name&gt;/specs/\n"
            "terraform validate        openspec validate --strict\n"
            "terraform plan            the change folder + openspec status\n"
            "terraform apply           /openspec-apply-change\n"
            "state file                openspec/specs/ after archive\n"
            "Sentinel / OPA            Claude Code hooks + critics",
            dark=False, size=16)
        + '</div>', top=112), 10, dark=False)

# ── 11 where it breaks ─────────────────────────────────────────────
SLIDES["WhereItBreaks"] = shell(
    PAD(H1("Where the analogy breaks", size=52)
        + steps([
            ("No plan engine", "Terraform diffs against real infrastructure. This &ldquo;plan&rdquo; is markdown an agent wrote and a human reads."),
            ("No drift detection", "Nothing tells you a developer shipped code that contradicts a spec. Reconciliation happens at archive time, on trust."),
            ("Not idempotent", "Apply twice, get two different implementations that both satisfy the spec."),
            ("So &mdash;", "It is an analogy about discipline, not about equivalent machinery. Thirty seconds spent conceding this buys you the room."),
        ]), top=118), 11)

# ── 13 the fork ────────────────────────────────────────────────────
SLIDES["TheFork"] = shell(
    PAD(H1("OpenSpec ships no TDD. Its workflow is a forkable schema.", size=42)
        + '<div style="margin-top: 30px; max-width: 44ch;">'
        + MONO("spec-driven   applyRequires: [" + m('"tasks"', MINT_PL) + "]\n"
               "spec-tdd      applyRequires: [" + m('"tests"', YELLOW) + ", " + m('"tasks"', MINT_PL) + "]", size=20)
        + '</div>'
        + '<p style="margin: 32px 0 0; font-family: Lato, Arial, sans-serif; font-weight: 700; font-size: 26px; '
          'color: ' + MINT + '; max-width: 34ch;">One artifact added. That is the honest size of the claim.</p>',
        top=112), 13)

# ── 14 concede ─────────────────────────────────────────────────────
SLIDES["Concede"] = shell(
    PAD(H1("The gate checks that a test plan exists. Not that a test ran.", dark=False, size=44)
        + '<div style="margin-top: 28px; display: flex; gap: 52px;">'
          '<div style="flex: 1 1 0;">' + LABEL("What it buys", SAGE_DK)
        + BODY("Deterministic ordering. The model cannot silently skip the step and self-report success.", dark=False, mw="30ch")
        + '</div><div style="flex: 1 1 0;">' + LABEL("What it does not", CORAL)
        + BODY("Red-green. Content is checked one layer up, by the suite, via a hook.", dark=False, mw="30ch")
        + '</div></div>'
        + '<div style="margin-top: 36px; border-left: 4px solid ' + YELLOW + '; padding-left: 20px;">'
          '<p style="margin: 0; font-family: Lato, Arial, sans-serif; font-weight: 700; font-size: 24px; '
          'color: ' + BLUE + '; max-width: 44ch;">Nobody in this field content-checks deterministically. '
          'Not Spec Kit, not Kiro, not BMAD, not Tessl.</p></div>', top=112), 14, dark=False)

# ── 15 the ladder ──────────────────────────────────────────────────
def rung(num, title, body, col, top=False):
    bg = "rgba(248,209,0,0.10)" if top else "transparent"
    return ('<div style="display: flex; gap: 22px; padding: 15px 18px; background: ' + bg
            + '; border-left: 3px solid ' + col + ';">'
            '<div style="font-family: Lato, Arial, sans-serif; font-weight: 900; font-size: 13px; '
            'letter-spacing: 0.13em; color: ' + col + '; min-width: 64px; padding-top: 4px;">RUNG ' + num + '</div>'
            '<div><div style="font-family: Lato, Arial, sans-serif; font-weight: 700; font-size: 21px; color: '
            + OFFWHITE + '; margin-bottom: 3px;">' + title + '</div>'
            '<div style="font-size: 15px; line-height: 1.5; color: ' + MINT_PL + '; max-width: 62ch;">'
            + body + '</div></div></div>')

SLIDES["Ladder"] = shell(
    PAD('<h1 style="margin: 0; font-family: Lato, Arial, sans-serif; font-weight: 900; font-size: 38px; '
        'line-height: 1.1; letter-spacing: -0.02em; color: ' + OFFWHITE + '; max-width: 34ch;">'
        'Everyone has a gate. Almost nobody has a gate that reads the spec.</h1>'
        + '<div style="display: flex; flex-direction: column; gap: 9px; margin-top: 24px;">'
        + rung("3", "The machine refuses", "An exit code or a state machine. <em>state: blocked</em>, PreToolUse deny, permissions.deny. Evaluated by the client, not the model.", YELLOW, top=True)
        + rung("2", "A human is asked", "&ldquo;Proceed anyway? (yes/no)&rdquo;. Real, valuable, and defeated by fatigue.", PEACH)
        + rung("1", "The author grades its own homework", "Non-deterministic review by the same class of system that produced the artifact.", SAGE)
        + rung("0", "Nobody checks", "Prose in the context window. &ldquo;NON-NEGOTIABLE&rdquo; in a markdown file. Volume is not a mechanism.", SAGE_DK)
        + '</div>', top=98), 15)

# ── 16 where this sits ─────────────────────────────────────────────
SLIDES["Landscape"] = shell(
    PAD(H1("Everyone ships a gate. Look at what it is pointed at.", dark=False, size=42)
        + '<div style="margin-top: 24px;">'
        + MONO(
            "                   Machine gate?   What it checks\n"
            "&mdash;\n"
            "Spec Kit           yes, aborts     approval + file presence\n"
            "AWS Kiro           yes, generic    tool calls, shell patterns\n"
            "BMAD-METHOD        " + m("none", CORAL) + "            &mdash;\n"
            "Tessl              yes, in CI      LLM-judged verifier files\n"
            "Bare Claude Code   strongest       whatever you write\n"
            "This stack         yes             " + m("the workflow&rsquo;s artifact graph", BLUE),
            dark=False, size=16)
        + '</div>'
        + '<p style="margin: 22px 0 0; font-size: 17px; color: #3B4A50;">Grep all eighteen of Spec Kit&rsquo;s '
          'core scripts for &ldquo;constitution&rdquo;: zero matches.</p>', top=104), 16, dark=False)

# ── 18 when to skip ────────────────────────────────────────────────
SLIDES["WhenToSkip"] = shell(
    PAD(H1("When to skip all of this", size=54)
        + '<div style="display: flex; flex-direction: column; gap: 13px; margin-top: 30px;">'
        + ''.join('<div style="display: flex; gap: 15px; align-items: baseline;">'
                  '<span style="color: ' + CORAL + '; font-weight: 700; font-size: 19px;">&mdash;</span>'
                  '<span style="font-size: 20px; line-height: 1.5; color: ' + OFFWHITE + '; max-width: 46ch;">'
                  + t + '</span></div>'
                  for t in ["A solo prototype you intend to throw away.",
                            "A one-line copy fix or a dependency bump.",
                            "When you are still exploring and do not yet know what you want."])
        + '</div>'
        + '<p style="margin: 36px 0 0; font-size: 18px; line-height: 1.6; color: ' + MINT
        + '; max-width: 54ch;">The value tracks two things: how many people need to agree, and how expensive '
          'a wrong guess is. A talk that claims a practice is universally correct is a talk nobody believes.</p>',
        top=112), 18)

# ── 19 takeaways ───────────────────────────────────────────────────
SLIDES["Takeaways"] = shell(
    PAD(H1("Three things to take back", dark=False, size=48)
        + '<div style="display: grid; grid-template-columns: repeat(3, minmax(0, 1fr)); gap: 36px; margin-top: 32px;">'
        + ''.join('<div style="border-top: 4px solid ' + c + '; padding-top: 16px;">' + LABEL(l, c)
                  + BODY(b, dark=False, mw="26ch") + '</div>'
                  for l, c, b in [
                      ("01 &middot; Diagnose first", SAGE_DK,
                       "Hallucinations come from missing ground truth, evicted context, ambiguity and a bias toward fluency. Prompt engineering addresses none of them durably."),
                      ("02 &middot; Write it down, in the repo", BLUE_2,
                       "A file survives the session, gets reviewed in a PR, and can be checked by CI. A prompt does none of that."),
                      ("03 &middot; Point a real gate at it", CORAL,
                       "Specs are the state. Tests are the acceptance criteria. Hooks are the policy engine. You do not get reliability by asking a model to be careful."),
                  ])
        + '</div>', top=112), 19, dark=False)

# ── 20 close ───────────────────────────────────────────────────────
SLIDES["ThankYou"] = shell(
    '<div style="position: absolute; left: 72px; right: 72px; top: 236px;">'
    '<h1 style="margin: 0; font-family: Lato, Arial, sans-serif; font-weight: 900; font-size: 84px; '
    'line-height: 1.0; letter-spacing: -0.03em; color: ' + OFFWHITE + ';">Thank you</h1>'
    + '<div style="width: 84px; height: 5px; background: ' + YELLOW + '; margin: 28px 0 22px;"></div>'
    + '<p style="margin: 0; font-size: 20px; line-height: 1.55; color: ' + MINT + '; max-width: 44ch;">'
      'Everything in this talk is in one public repository &mdash; the runbook, the hooks, and a script '
      'that re-verifies every claim.</p>'
    + '<p style="margin: 26px 0 0; font-family: \'JetBrains Mono\', monospace; font-size: 22px; color: '
      + YELLOW + ';">github.com/faldyfin/devopsday2026</p>'
    + '</div>', 20)

# ── write ──────────────────────────────────────────────────────────
order = ["Main", "Contents", "Divider01", "TheBait", "NotABug", "FourCauses", "Durability",
         "Divider02", "Vocabulary", "Mapping", "WhereItBreaks",
         "Divider03", "TheFork", "Concede", "Ladder", "Landscape",
         "Divider04", "WhenToSkip", "Takeaways", "ThankYou"]

for name in order:
    open(name + ".dc.html", "w").write(SLIDES[name])

COLS = 4
boards = []
for i, name in enumerate(order):
    boards.append({"file": name + ".dc.html",
                   "x": (i % COLS) * (W + 90), "y": (i // COLS) * (H + 140),
                   "w": W, "h": H, "print": "fixed"})
json.dump({"artboards": boards, "launch": {"view": "focused", "file": "Main.dc.html"}},
          open("canvas.json", "w"), indent=2)

print("wrote", len(order), "artboards +", "canvas.json")


# ── presenter ──────────────────────────────────────────────────────
# A standalone deck you actually present from: arrow keys, fullscreen,
# one slide at a time. Built by lifting each artboard's root frame, so the
# copy never diverges from the canvas.
PRESENTER = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Taming the AI</title>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Lato:wght@400;700;900&family=Onest:wght@400;500;600&family=JetBrains+Mono:wght@400;700&display=swap">
<style>
  * { box-sizing: border-box; }
  html, body { margin: 0; height: 100%; background: #02222F; overflow: hidden; }
  a { color: @@MINT@@; text-decoration: none; }
  #deck { position: fixed; inset: 0; display: grid; place-items: center; }
  .slide {
    position: absolute; width: @@W@@px; height: @@H@@px;
    transform-origin: center center; opacity: 0; pointer-events: none;
  }
  .slide.on { opacity: 1; pointer-events: auto; }
  #hud {
    position: fixed; bottom: 14px; right: 18px; z-index: 10;
    font-family: 'JetBrains Mono', ui-monospace, monospace; font-size: 12px;
    letter-spacing: 0.08em; color: #4E7182; font-variant-numeric: tabular-nums;
    background: rgba(2,34,47,0.75); padding: 5px 9px; border-radius: 3px;
  }
  #help {
    position: fixed; bottom: 14px; left: 18px; z-index: 10;
    font-family: 'JetBrains Mono', ui-monospace, monospace; font-size: 11px;
    letter-spacing: 0.05em; color: #3D5C6B; transition: opacity 400ms ease;
  }
  #help.fade { opacity: 0; }
  #bar { position: fixed; top: 0; left: 0; height: 3px; background: @@YELLOW@@; z-index: 10; transition: width 160ms ease; }
  @media (prefers-reduced-motion: reduce) { #bar { transition: none; } }
</style>
</head>
<body>
<div id="bar"></div>
<div id="deck">
@@SLIDES@@
</div>
<div id="hud"><span id="cur">1</span> / @@N@@</div>
<div id="help">&larr; &rarr; move &middot; F fullscreen &middot; Home first</div>
<script>
  var slides = Array.prototype.slice.call(document.querySelectorAll('.slide'));
  var i = 0, W = @@W@@, H = @@H@@;

  function fit() {
    var s = Math.min(window.innerWidth / W, window.innerHeight / H);
    slides.forEach(function (el) { el.style.transform = 'scale(' + s + ')'; });
  }

  function show(n) {
    i = Math.max(0, Math.min(slides.length - 1, n));
    slides.forEach(function (el, k) { el.classList.toggle('on', k === i); });
    document.getElementById('cur').textContent = String(i + 1);
    document.getElementById('bar').style.width = ((i + 1) / slides.length * 100) + '%';
    if (location.hash !== '#' + (i + 1)) history.replaceState(null, '', '#' + (i + 1));
  }

  document.addEventListener('keydown', function (e) {
    if (e.key === 'ArrowRight' || e.key === ' ' || e.key === 'PageDown' || e.key === 'ArrowDown') { e.preventDefault(); show(i + 1); }
    else if (e.key === 'ArrowLeft' || e.key === 'PageUp' || e.key === 'ArrowUp') { e.preventDefault(); show(i - 1); }
    else if (e.key === 'Home') { e.preventDefault(); show(0); }
    else if (e.key === 'End') { e.preventDefault(); show(slides.length - 1); }
    else if (e.key === 'f' || e.key === 'F') {
      if (document.fullscreenElement) document.exitFullscreen();
      else document.documentElement.requestFullscreen && document.documentElement.requestFullscreen();
    }
  });

  // Click / tap advances; the left eighth goes back, for a handheld clicker.
  document.getElementById('deck').addEventListener('click', function (e) {
    show(e.clientX < window.innerWidth / 8 ? i - 1 : i + 1);
  });

  window.addEventListener('resize', fit);
  fit();
  show(parseInt((location.hash || '#1').slice(1), 10) - 1 || 0);
  setTimeout(function () { document.getElementById('help').classList.add('fade'); }, 4000);
</script>
</body>
</html>
"""

frames = []
for idx, name in enumerate(order):
    src = open(name + ".dc.html").read()
    root = src.split("</helmet>", 1)[1].rsplit("</x-dc>", 1)[0].strip()
    frames.append('<div class="slide" data-name="' + name + '">' + root + "</div>")

open("taming-the-ai-presenter.html", "w").write(
    PRESENTER.replace("@@SLIDES@@", "\n".join(frames))
             .replace("@@W@@", str(W)).replace("@@H@@", str(H))
             .replace("@@N@@", str(len(order)))
             .replace("@@MINT@@", MINT).replace("@@YELLOW@@", YELLOW))
print("wrote taming-the-ai-presenter.html")
