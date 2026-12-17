fn first_number(values: &[i32]) -> Result<i32, String> {
    let first = values.first()?; // Option에 ?를 썼는데 반환 타입은 Result
    Ok(*first)
}

fn main() {
    println!("{:?}", first_number(&[1, 2]));
}
