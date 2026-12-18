// 접근성 보정. 외부 요청 없음. Material은 960px 미만의 메뉴(서랍) 버튼에 키보드 조작을 주지 않는다(서랍을 열 수 없고, 닫힌 서랍의 링크로 보이지 않게 포커스가 간다).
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
});
