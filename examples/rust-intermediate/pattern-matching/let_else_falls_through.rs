fn print_label(label: Option<&str>) {
    let Some(label) = label else {
        println!("no label");
    };
    println!("label: {label}");
}

fn main() {
    print_label(None);
}
