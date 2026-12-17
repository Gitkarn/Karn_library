fn main() {
    let mut v = vec![1, 2, 3];
    for x in &v {
        println!("첫 원소: {x}");
        v.push(9); // 이 뒤에 x와 반복자를 더 쓰지 않는다(break로 끝낸다)
        break;
    }
    println!("{}", v.len());
}
