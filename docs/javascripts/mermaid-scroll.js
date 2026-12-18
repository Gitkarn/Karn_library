// 좁은 화면에서 Mermaid 도표가 축소되어 글자가 작아지는 문제(MER-01)를 막기 위해
// Material이 생성한 div.mermaid 요소를 가로 스크롤 래퍼로 감싼다.
// Material이 닫힌 shadow DOM을 쓰므로 호스트 요소(.mermaid)에 최소 폭을 주고 바깥 래퍼에서 가로 스크롤한다.
document$.subscribe(() => {
  const wrapAll = () => {
    for (const el of document.querySelectorAll(".md-typeset div.mermaid")) {
      if (el.parentElement && el.parentElement.classList.contains("mermaid-scroll")) continue;
      const wrap = document.createElement("div");
      wrap.className = "mermaid-scroll";
      el.parentNode.insertBefore(wrap, el);
      wrap.appendChild(el);
    }
  };
  wrapAll();
  const root = document.querySelector(".md-content__inner");
  if (!root) return;
  const obs = new MutationObserver(wrapAll);
  obs.observe(root, { childList: true, subtree: true });
});
