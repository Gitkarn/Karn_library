fn main() {
    let composed = "é";
    let decomposed = "e\u{0301}";
    let mixed = "A한e\u{0301}";

    // 1단계: 두 표기의 바이트 수와 스칼라 수를 출력합니다.
    // 2단계: 바이트 제한 이내의 가장 긴 UTF-8 접두사를 구합니다.
    // 3단계: 빈 입력, 정확한 경계, 경계 중간, 초과를 검사합니다.
    println!("{composed:?} {decomposed:?} {mixed:?}");
}
