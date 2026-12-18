// 드로어·태블릿 좌측 트리를 현재 강이 보이는 위치로 스크롤한다(1220px 이상은 Material이 한다). 외부 요청 없음, JS가 꺼져도 트리는 읽을 수 있다.
document$.subscribe(() => {
  const a = [...document.querySelectorAll(".md-nav--primary .md-nav__link--active")].find((e) => e.offsetParent);
  if (a && matchMedia("(max-width: 76.234375em)").matches) for (const c of [a.closest(".md-nav__list"), a.closest(".md-sidebar__scrollwrap")]) c.scrollTop += a.getBoundingClientRect().top - c.getBoundingClientRect().top - c.clientHeight / 2;
});
