fn main() {
    let mut v = vec![1, 2, 3];
    for x in &v {
        println!("첫 원소: {x}");
        v.push(9); // 이 뒤에 x나 반복을 쓰지 않는다: 바로 break로 끝난다
        break;
    }
    println!("{}", v.len());
}
