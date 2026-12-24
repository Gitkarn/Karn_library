// 접근성 보정. 외부 요청 없음. PC 트리, 모바일 메뉴 버튼, 코드 복사 알림, 404 검색 버튼에 적용한다.
const desktopTree = matchMedia("screen and (min-width: 76.25em)");
const branchLabel = '.md-nav--primary label.md-nav__link[for^="__nav_"][tabindex="0"]';

function updateDesktopTree() {
  for (const label of document.querySelectorAll(branchLabel)) {
    if (desktopTree.matches) {
      label.setAttribute("role", "button");
      label.setAttribute("aria-expanded", label.control.checked);
    } else {
      label.removeAttribute("role");
      label.removeAttribute("aria-expanded");
    }
  }
}

desktopTree.addEventListener("change", updateDesktopTree);
document.addEventListener("change", (event) => {
  const control = event.target;
  if (!desktopTree.matches || !(control instanceof HTMLInputElement) || !control.matches(".md-nav__toggle")) return;
  const label = [...control.labels].find((item) => item.matches(branchLabel));
  label?.setAttribute("aria-expanded", control.checked);
});

document.addEventListener("keydown", (event) => {
  const label = event.target;
  if (!desktopTree.matches || !(label instanceof HTMLLabelElement) || !label.matches(branchLabel)) return;
  if (event.key !== "Enter" && event.key !== " ") return;
  event.preventDefault();
  // Material은 window의 Enter에서 같은 라벨을 클릭한다. 여기서 전파를 막고 두 키를 한 번씩 처리한다.
  event.stopPropagation();
  if (!event.repeat) label.click();
});

document$.subscribe(() => {
  const primary = document.querySelector(".md-nav--primary");
  primary?.querySelector("a.md-nav__link--active")?.setAttribute("aria-current", "page");
  const heading = primary?.querySelector(":scope > .md-nav__list > .md-nav__item--section.md-nav__item--active > label.md-nav__link");
  if (heading && !heading.querySelector(".md-nav__current-path")) {
    const branches = primary.querySelectorAll(".md-nav__item--active > label.md-nav__link[tabindex='0'] > .md-ellipsis");
    if (branches.length) {
      const path = document.createElement("span");
      path.className = "md-nav__current-path";
      // 본문의 탐색 경로에 같은 정보가 있으므로 스크린리더에서 반복하지 않는다.
      path.setAttribute("aria-hidden", "true");
      path.textContent = Array.from(branches, (branch) => branch.textContent.trim()).join(" › ");
      heading.append(path);
    }
  }
  updateDesktopTree();

  const drawer = document.getElementById("__drawer");
  const menu = document.querySelector("label.md-header__button[for=__drawer]");
  const narrow = matchMedia("(max-width: 59.984375em)"); // 서랍이 쓰이는 폭. 960px 이상에서 이 라벨은 display:none이라 아래 속성은 영향이 없다.
  if (drawer && menu) {
    menu.setAttribute("role", "button");
    menu.setAttribute("tabindex", "0");
    menu.setAttribute("aria-label", "메뉴");
    menu.setAttribute("aria-expanded", drawer.checked);
    drawer.addEventListener("change", () => {
      menu.setAttribute("aria-expanded", drawer.checked);
      if (!narrow.matches) return;
      const sidebar = document.querySelector(".md-sidebar--primary");
      if (drawer.checked) {
        // tree-scroll.js가 현재 강을 가운데로 스크롤해 둔다. 포커스가 그 스크롤을 되돌리거나 화면 밖에 놓이지 않게, 현재 강 항목(서랍에서는 키보드로 닿지 않는 목차 토글 라벨)과
        // 세로로 가장 가까운 링크에 preventScroll로 포커스한다. 현재 강이 없으면(404 등) 첫 링크가 된다.
        const tree = (e) => e.offsetParent && !e.closest(".md-nav--secondary"); // 서랍 안의 현재 강 목차(.md-nav--secondary)는 옆으로 밀려 있어 제외한다
        const active = [...sidebar.querySelectorAll(".md-nav__link--active")].filter(tree).pop();
        const y = active ? active.getBoundingClientRect().top : 0;
        const near = [...(active?.closest(".md-nav") || sidebar).querySelectorAll("a[href], label[tabindex='0']")]
          .filter((e) => tree(e) && e.offsetHeight)
          .sort((p, q) => Math.abs(p.getBoundingClientRect().top - y) - Math.abs(q.getBoundingClientRect().top - y))[0];
        if (near) near.focus({ preventScroll: true });
      } else if (sidebar.contains(document.activeElement)) menu.focus(); // 닫힌 서랍은 숨겨지므로 포커스를 버튼으로 돌린다
    });
    // role=button인 라벨은 Enter·Space로 누른다. label.click()이 연결된 체크박스를 토글하고 change 이벤트를 낸다.
    menu.addEventListener("keydown", (e) => {
      if (e.key === "Enter" || e.key === " ") {
        e.preventDefault();
        menu.click();
      }
    });
    document.addEventListener("keydown", (e) => {
      if (e.key === "Escape" && drawer.checked && narrow.matches && !document.getElementById("__search")?.checked) drawer.click();
    });
  }
  // 404의 "검색 열기": 헤더 검색 아이콘처럼 검색을 열고 입력창에 포커스를 둔다(라벨 클릭은 포커스를 옮기지 않았다).
  document.querySelector("button.open-search")?.addEventListener("click", () => {
    const search = document.getElementById("__search");
    if (!search.checked) search.click();
    document.querySelector(".md-search__input").focus();
  });
  // 코드 복사 알림(.md-dialog)은 opacity로만 숨겨져 접근성 트리에 남으므로 live region 속성만 주면 문구가 바뀔 때 읽힌다.
  const dialog = document.querySelector("[data-md-component=dialog]");
  if (dialog) {
    dialog.setAttribute("role", "status");
    dialog.setAttribute("aria-live", "polite");
  }
});
