import { afterEach, beforeEach, describe, expect, it } from "vitest";
import toolbarCssUrl from "../../debug_toolbar/static/debug_toolbar/css/toolbar.css?url";

describe("djdt.init() in the shadow DOM", () => {
    let host;
    let shadow;
    let djDebug;

    beforeEach(() => {
        host = document.createElement("div");
        host.id = "djDebugRoot";
        document.body.appendChild(host);
        shadow = host.attachShadow({ mode: "open" });
        djDebug = document.createElement("div");
        djDebug.id = "djDebug";
        djDebug.className = "djdt-hidden";
        djDebug.hidden = true;
        djDebug.dataset.defaultShow = "true";
        djDebug.innerHTML = `
            <div class="djdt-hidden" id="djDebugToolbarHandle"></div>
            <div class="djdt-hidden" id="djDebugToolbar">
                <ul id="djDebugPanelList"></ul>
            </div>
            <div id="djDebugWindow" class="djdt-panelContent djdt-hidden"></div>
        `;
        shadow.appendChild(djDebug);
    });

    afterEach(() => {
        document.body.removeChild(host);
        localStorage.removeItem("djdt.show");
        localStorage.removeItem("djdt.user-theme");
    });

    async function init() {
        if (globalThis.djdt) {
            globalThis.djdt.init();
        } else {
            // The module runs djdt.init() on import.
            await import(
                "../../debug_toolbar/static/debug_toolbar/js/toolbar.js"
            );
        }
    }

    it("keeps #djDebug hidden until toolbar.css loads", async () => {
        const link = document.createElement("link");
        link.rel = "stylesheet";
        shadow.prepend(link);

        await init();
        expect(djDebug.hidden).toBe(true);
        expect(getComputedStyle(djDebug).display).toBe("none");

        const loaded = new Promise((resolve, reject) => {
            link.addEventListener("load", resolve);
            link.addEventListener("error", reject);
        });
        link.href = toolbarCssUrl;
        await loaded;
        expect(djDebug.hidden).toBe(false);
        expect(getComputedStyle(djDebug).display).toBe("block");
    });

    it("opens the panel named by aria-controls even with extra link classes", async () => {
        djDebug.querySelector("#djDebugPanelList").innerHTML = `
            <li><a href="#" class="SQLPanel extra" aria-controls="SQLPanel"
                aria-expanded="false">SQL</a></li>
        `;
        djDebug.insertAdjacentHTML(
            "beforeend",
            `<div id="SQLPanel" class="djdt-panelContent djdt-hidden">
                <div class="djDebugPanelContent"><div class="djdt-scroll"></div></div>
            </div>`
        );
        await init();

        const link = djDebug.querySelector("a");
        const panel = djDebug.querySelector("#SQLPanel");
        link.click();
        expect(panel.classList.contains("djdt-hidden")).toBe(false);
        expect(link.getAttribute("aria-expanded")).toBe("true");

        link.click();
        expect(panel.classList.contains("djdt-hidden")).toBe(true);
        expect(link.getAttribute("aria-expanded")).toBe("false");
    });

    it("ignores a panel link whose target is missing", async () => {
        djDebug.querySelector("#djDebugPanelList").innerHTML = `
            <li><a href="#" class="SQLPanel" aria-controls="SQLPanel"
                aria-expanded="false">SQL</a></li>
        `;
        await init();

        const link = djDebug.querySelector("a");
        link.click();
        expect(link.getAttribute("aria-expanded")).toBe("false");
    });

    it("removes hidden at once when no stylesheet is pending", async () => {
        await init();
        expect(djDebug.hidden).toBe(false);
    });
});
