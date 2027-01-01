import { beforeAll, beforeEach, describe, expect, it } from "vitest";

describe("timer panel", () => {
    let djDebugRoot;
    let djDebug;
    let panel;

    beforeAll(async () => {
        djDebugRoot = document.createElement("div");
        djDebugRoot.id = "djDebugRoot";
        djDebugRoot.innerHTML = `
            <div id="djDebug">
                <div id="djDebugToolbarHandle"></div>
                <div id="djDebugToolbar"></div>
                <div id="djDebugWindow"></div>
                <div id="TimerPanel"></div>
            </div>
        `;
        document.body.appendChild(djDebugRoot);
        djDebug = djDebugRoot.querySelector("#djDebug");
        panel = djDebugRoot.querySelector("#TimerPanel");
        await import("../../debug_toolbar/static/debug_toolbar/js/toolbar.js");
    });

    beforeEach(() => {
        panel.innerHTML = `
            <div id="djDebugBrowserTiming" class="djdt-hidden">
                <table><tbody id="djDebugBrowserTimingTableBody"></tbody></table>
            </div>
        `;
    });

    function render() {
        djDebug.dispatchEvent(
            new CustomEvent("djdt.panel.render", {
                detail: { panelId: "TimerPanel" },
            })
        );
    }

    it("fills the browser timing once", () => {
        render();
        render();
        expect(panel.querySelectorAll("tbody tr").length).toBe(8);
        expect(
            panel
                .querySelector("#djDebugBrowserTiming")
                .classList.contains("djdt-hidden")
        ).toBe(false);
    });

    it("ignores a panel whose data has expired", () => {
        const errors = [];

        function onError(event) {
            return errors.push(event.message);
        }

        globalThis.addEventListener("error", onError);
        panel.innerHTML = "<p>Data for this panel isn't available anymore.</p>";
        render();
        globalThis.removeEventListener("error", onError);
        expect(errors).toEqual([]);
    });
});
