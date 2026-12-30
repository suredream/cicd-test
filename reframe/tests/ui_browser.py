"""Opt-in browser smoke: python -m tests.ui_browser (Playwright + Chromium)."""
import os,sys,tempfile,subprocess,time,re,urllib.request,urllib.error
from pathlib import Path
from playwright.sync_api import sync_playwright,expect

def main():
    with tempfile.TemporaryDirectory() as temp:
        root=Path(temp)/"workspace"
        proc=subprocess.Popen([sys.executable,"-m","ui.server","--root",str(root),"--port","0","--count","1000"],stdout=subprocess.PIPE,text=True)
        try:
            url=proc.stdout.readline().strip().split()[-1]
            assert url.startswith("http://127.0.0.1:")
            # Unauthenticated and cross-origin writes are denied.
            for headers in ({"Content-Type":"application/json"},{"Content-Type":"application/json","Origin":"https://example.org"}):
                try:urllib.request.urlopen(urllib.request.Request(url+"api/selection",data=b"{}",headers=headers));raise AssertionError("unexpected write success")
                except urllib.error.HTTPError as e:assert e.code==403,e.code
            with sync_playwright() as p:
                opts={"args":["--no-sandbox"]}
                if os.environ.get("CHROMIUM_PATH"):opts["executable_path"]=os.environ["CHROMIUM_PATH"]
                browser=p.chromium.launch(**opts)
                page=browser.new_page(viewport={"width":1440,"height":900});errors=[]
                page.on("pageerror",lambda e:errors.append(str(e)))
                page.goto(url);expect(page.locator("#match-count")).to_contain_text("matching messages")
                expect(page.locator("#selected-count")).to_have_text("0")
                # Multiple independent square native checkboxes, no strike styling.
                check=page.locator("#message-rows input[type=checkbox]")
                check.nth(0).check();expect(page.locator("#selected-count")).to_have_text("1")
                check.nth(1).check();expect(page.locator("#selected-count")).to_have_text("2")
                assert page.locator("#message-rows .row-title").nth(0).evaluate("(e)=>getComputedStyle(e).textDecorationLine")=="none"
                page.locator("#message-rows .row-title").nth(0).click();expect(page.locator("#detail-pane h2")).to_be_visible()
                assert page.locator("#selected-count").inner_text()=="2"
                page.locator("#next").click();expect(page.locator("#page-info")).to_contain_text("Page 2")
                expect(page.locator("#selected-count")).to_have_text("2")
                page.locator("#query").fill("status:bogus");page.locator("#query").press("Enter");expect(page.locator("#query-error")).to_be_visible()
                expect(page.locator("#selected-count")).to_have_text("2")
                page.locator("#query").fill("status:ready");page.locator("#query").press("Enter");expect(page.locator("#query-error")).not_to_be_visible();expect(page.locator("#selected-count")).to_have_text("2")
                # Historical include does not mutate status.
                page.locator("#add-history").click();page.get_by_role("textbox",name="Search all history").fill("status:dismissed")
                expect(page.locator("#modal .modal-row").first).to_contain_text("dismissed")
                page.locator("#modal .modal-row").first.get_by_role("button",name="Add",exact=True).click()
                expect(page.locator("#selected-count")).to_have_text("3");page.get_by_role("button",name="Done",exact=True).click()
                page.screenshot(path="/tmp/reframe-ui-messages.png",full_page=True)
                page.locator("#compose").click();page.locator("#objective").fill("Review the skill registry design")
                page.locator("#preview-btn").click();expect(page.locator("#create-session")).to_be_enabled()
                expect(page.locator("#preview")).to_contain_text("Output Contract")
                page.screenshot(path="/tmp/reframe-ui-composer.png",full_page=True)
                page.locator("#create-session").click();expect(page.locator("#session-detail h2")).to_contain_text("Review the skill registry design")
                page.get_by_role("button",name="Start mock session").click();expect(page.locator("#session-detail .status").first).to_have_text("running")
                page.get_by_role("button",name="Result",exact=True).click();page.get_by_role("button",name="Load mock result").click();expect(page.get_by_role("textbox",name="Result JSON")).to_have_value(re.compile("session_id"))
                page.get_by_role("button",name="Receive result").click();expect(page.get_by_role("button",name="Accept result")).to_be_visible()
                page.get_by_role("button",name="Accept result").click();page.get_by_role("textbox",name="Reviewer name").fill("browser test");page.get_by_role("button",name="Confirm",exact=True).click()
                expect(page.get_by_role("button",name="Close session",exact=True)).to_be_visible()
                page.get_by_role("button",name="Close session",exact=True).click();page.get_by_role("button",name="Confirm",exact=True).click()
                expect(page.locator("#session-detail .status").first).to_have_text("closed")
                page.screenshot(path="/tmp/reframe-ui-session.png",full_page=True)
                assert not errors,errors
                browser.close()
            print("PASS: real headless Chromium, 1000 messages, multi-select, cross-page/query, history include, preview, session closure, HTTP origin/token rejection")
        finally:
            proc.terminate();proc.wait(timeout=5)
if __name__=="__main__":main()
