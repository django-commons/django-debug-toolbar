import { afterEach, beforeEach, describe, expect, test } from "vitest";
import toolbarCssUrl from "../../debug_toolbar/static/debug_toolbar/css/toolbar.css?url";

describe("toolbar.js", () => {
    let host;
    let shadow;
    let djDebug;

    beforeEach(async () => {
        document.documentElement.style.colorScheme = "";
        host = document.createElement("div");
        host.id = "djDebugRoot";
        document.body.appendChild(host);
        shadow = host.attachShadow({ mode: "open" });
        const link = document.createElement("link");
        link.rel = "stylesheet";
        shadow.appendChild(link);
        djDebug = document.createElement("div");
        djDebug.id = "djDebug";
        djDebug.dataset.defaultShow = "true";
        djDebug.innerHTML = `
            <div class="djdt-hidden" id="djDebugToolbarHandle"></div>
            <div class="djdt-hidden" id="djDebugToolbar">
                <ul id="djDebugPanelList">
                    <li>
                        <a id="djToggleColorSchemeButton" href="#">
                            <span class="djdt-color-scheme-icons">
                                <svg class="color-scheme-light"></svg>
                                <svg class="color-scheme-dark"></svg>
                            </span>
                            Color scheme<br>
                            <small class="djdt-color-scheme-subtitle">
                                <span class="color-scheme-light">Light</span>
                                <span class="color-scheme-dark">Dark</span>
                            </small>
                        </a>
                    </li>
                </ul>
            </div>
            <div id="djDebugWindow" class="djdt-panelContent djdt-hidden"></div>
        `;
        shadow.appendChild(djDebug);
        await new Promise((resolve, reject) => {
            link.addEventListener("load", resolve, { once: true });
            link.addEventListener("error", reject, { once: true });
            link.href = toolbarCssUrl;
        });
        if (globalThis.djdt) {
            globalThis.djdt.init();
        } else {
            await import(
                "../../debug_toolbar/static/debug_toolbar/js/toolbar.js"
            );
        }
    });

    afterEach(() => {
        host.remove();
        document.documentElement.removeAttribute("style");
        delete document.documentElement.dataset.theme;
    });

    test("follow page color scheme", () => {
        expect(document.documentElement.style.colorScheme).toBe("");
        expect(getComputedStyle(djDebug).color).toBe("rgb(0, 0, 0)");
    });

    test("render light icon and subtitle", () => {
        expect(
            getComputedStyle(djDebug.querySelector("svg.color-scheme-light"))
                .color
        ).toBe("rgb(255, 255, 255)");
        expect(
            getComputedStyle(
                djDebug.querySelector(
                    ".djdt-color-scheme-subtitle .color-scheme-light"
                )
            ).color
        ).toBe("rgb(153, 153, 153)");
    });

    test("toggle page color scheme", () => {
        const toggleButton = djDebug.querySelector(
            "#djToggleColorSchemeButton"
        );

        toggleButton.click();
        expect(document.documentElement.style.colorScheme).toBe("dark");
        expect(host.style.colorScheme).toBe("dark");

        toggleButton.click();
        expect(document.documentElement.style.colorScheme).toBe("light");
        expect(host.style.colorScheme).toBe("light");
    });

    test("render dark icon and subtitle", () => {
        djDebug.querySelector("#djToggleColorSchemeButton").click();
        expect(
            getComputedStyle(djDebug.querySelector("svg.color-scheme-dark"))
                .color
        ).toBe("rgb(255, 255, 255)");
        expect(
            getComputedStyle(
                djDebug.querySelector(
                    ".djdt-color-scheme-subtitle .color-scheme-dark"
                )
            ).color
        ).toBe("rgb(153, 153, 153)");
    });

    test("set Django admin theme without persisting", () => {
        const adminThemeToggle = document.createElement("button");
        adminThemeToggle.className = "theme-toggle";
        document.body.append(adminThemeToggle);
        document.documentElement.dataset.theme = "auto";
        try {
            djDebug.querySelector("#djToggleColorSchemeButton").click();
            expect(document.documentElement.dataset.theme).toBe("dark");
            expect(localStorage.getItem("theme")).toBeNull();
        } finally {
            adminThemeToggle.remove();
        }
    });

    test("keep Django admin theme unset on non-admin pages", () => {
        djDebug.querySelector("#djToggleColorSchemeButton").click();
        expect(document.documentElement.dataset.theme).toBeUndefined();
        expect(document.documentElement.style.colorScheme).toBe("dark");
    });
});
