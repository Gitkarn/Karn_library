struct Reading {
    sensor: String,
    value: i32,
}

enum Event {
    Reading(Reading),
    Offline,
}

fn main() {
    let events = [
        Event::Reading(Reading {
            sensor: String::from("north"),
            value: 20,
        }),
        Event::Reading(Reading {
            sensor: String::from("south"),
            value: 19,
        }),
        Event::Offline,
    ];

    // 1~2단계에서 공유 참조를 match하고 출력할 상태를 구분합니다.
    for event in &events {
        if let Event::Reading(reading) = event {
            println!("{}: {}", reading.sensor, reading.value);
        }
    }

    // 3단계에서 let ... else로 측정값이 없는 반복을 건너뜁니다.
}
