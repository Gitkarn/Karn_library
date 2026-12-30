struct Draft {
    label: String,
}

fn main() {
    let mut saved = Draft {
        label: String::from("  stock  "),
    };
    {
        let typed = String::from("  pickup  ");
        // 1. 두 후보를 trim하고 긴 쪽을 빌려 반환한다.
        println!("candidates={:?}, {typed:?}", saved.label);
        // 2. 바깥에서도 출력할 수 있도록 선택한 문자열을 소유한다.
    }
    // 3. 메서드로 saved.label만 빌리고, 마지막 사용 뒤 label을 수정한다.
    saved.label.push('!');
    println!("{}", saved.label);
}
