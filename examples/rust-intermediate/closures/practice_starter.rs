fn main() {
    let label = String::from("deploy");
    let minutes = 2;
    let ticket = String::from("nightly");

    println!("label: {label}, minutes: {minutes}, ticket: {ticket}");

    // 1단계에서 label을 빌리는 클로저를 두 번 호출합니다.
    // 2단계에서 minutes를 2씩 늘리는 클로저를 두 번 호출합니다.
    // 3단계에서 ticket을 소유한 값을 반환하는 클로저를 한 번 호출합니다.
}
