// --8<-- [start:choose]
fn choose_label<'a>(left: &'a str, right: &'a str) -> &'a str {
    let left = left.trim();
    let right = right.trim();
    if left.len() >= right.len() {
        left
    } else {
        right
    }
}
// --8<-- [end:choose]

// --8<-- [start:method]
struct Draft {
    label: String,
}

impl Draft {
    fn visible_label(&self, mode: &str) -> &str {
        if mode == "hide" {
            // 문자열 리터럴은 반환에 필요한 기간 동안 유효하다.
            "hidden"
        } else {
            self.label.trim()
        }
    }
}
// --8<-- [end:method]

fn main() {
    let mut saved = Draft {
        label: String::from("  stock  "),
    };

    println!("longer={}", choose_label("  pickup  ", " stock "));

    // --8<-- [start:owned]
    let chosen;
    {
        let typed = String::from("  pickup  ");
        chosen = choose_label(&saved.label, &typed).to_owned();
    }
    println!("owned={chosen}");
    // --8<-- [end:owned]

    // --8<-- [start:last_use]
    let label;
    {
        let mode = String::from("normal");
        label = saved.visible_label(&mode);
    }
    println!("borrowed={label}"); // label의 마지막 사용
    saved.label = String::from("restock");
    println!("updated={}", saved.label);
    // --8<-- [end:last_use]
}
