"""Click every choice of every quiz on a page, on a phone and on a desktop. Usage: python3 tests/quiz.py [PAGE.html]

Needs Playwright like check_figures.py. Set CHROMIUM to use an installed browser.
"""
import os
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright

page_file = Path(sys.argv[1] if len(sys.argv) > 1 else Path(__file__).parent.parent / "index.html").resolve()
problems, count = [], 0


def check(ok, what):
    if not ok:
        problems.append(what)


with sync_playwright() as p:
    browser = p.chromium.launch(executable_path=os.environ.get("CHROMIUM"))
    for width in (390, 1200):
        page = browser.new_page(viewport={"width": width, "height": 900})
        page.on("pageerror", lambda e: problems.append(f"script error: {e}"))
        page.goto(page_file.as_uri())
        quizzes = page.locator(".quiz").all()
        count = len(quizzes)
        check(count, "no quizzes on the page")
        for number, quiz in enumerate(quizzes, 1):
            true = quiz.locator("details > ul").first.locator("> li > input").evaluate_all("boxes => boxes.map(b => b.checked)")
            many = "all" in quiz.get_attribute("class").split()
            open_reasons = lambda: quiz.locator(".quiz-why:not(:empty)").count()
            # the list, with mouse and with keyboard, and the places in the figure do the same
            ways = [("list", quiz.locator(".quiz-choice label"), lambda e: e.click()), ("keyboard", quiz.locator(".quiz-choice input"), lambda e: e.press("Space"))]
            if quiz.get_attribute("data-at"):
                ways.append(("figure", quiz.locator(".quiz-hit rect"), lambda e: e.click()))
            for way, targets, choose in ways:
                name = f"{width} px, quiz {number}, {way}"
                check(targets.count() == len(true), f"{name}: {targets.count()} places for {len(true)} choices")
                for i, ok in enumerate(true[:targets.count()]):
                    choose(targets.nth(i))
                    solved = ok and not many
                    check(open_reasons() == (len(true) if solved else 1), f"{name}, choice {i + 1}: wrong number of explanations")
                    check(quiz.locator(".is-true" if ok else ".is-false").count() == (2 if quiz.get_attribute("data-at") else 1), f"{name}, choice {i + 1}: wrong mark")
                    choose(targets.nth(i))
                    check(open_reasons() == 0 and quiz.locator("input:checked").count() == sum(true), f"{name}, choice {i + 1}: a second click does not take it back")
                if many:
                    for on in (True, False):
                        for i, ok in enumerate(true):
                            if ok:
                                choose(targets.nth(i))
                        check(open_reasons() == (len(true) if on else 0), f"{name}: all true choices {'do not open' if on else 'do not close'} the explanations")
        page.close()
    browser.close()
print(*problems, f"{count} quizzes, {len(problems)} problems", sep="\n")
sys.exit(1 if problems else 0)
