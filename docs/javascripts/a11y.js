// 접근성 보정. 외부 요청 없음. Material은 960px 미만의 메뉴(서랍) 버튼과 코드 복사 알림에 키보드·스크린리더 처리를 하지 않는다. 404의 "검색 열기" 버튼도 여기서 연결한다.
document$.subscribe(() => {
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
