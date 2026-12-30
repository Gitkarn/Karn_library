struct Job {
    label: String,
    minutes: u32,
}

fn main() {
    let jobs = vec![
        Job {
            label: String::from("format"),
            minutes: 2,
        },
        Job {
            label: String::from("deploy"),
            minutes: 7,
        },
    ];
    for job in &jobs {
        println!("{}: {}", job.label, job.minutes);
    }

    // 1단계에서 값을 읽고 각 소요 시간을 2분 늘립니다.
    // 2단계에서 4분 이상인 작업의 합계를 구합니다.
    // 3단계에서 벡터를 소비하고 소유한 작업 이름을 출력합니다.
}
