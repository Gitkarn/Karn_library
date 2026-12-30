struct Job {
    label: String,
    minutes: u32,
}

// --8<-- [start:bounds]
fn read_twice<F: Fn() -> usize>(run: F) -> (usize, usize) {
    (run(), run())
}

fn update_twice<F: FnMut() -> u32>(mut run: F) -> (u32, u32) {
    (run(), run())
}

fn finish<F: FnOnce() -> Vec<Job>>(run: F) -> Vec<Job> {
    run()
}
// --8<-- [end:bounds]

fn main() {
    let mut jobs = vec![
        Job {
            label: String::from("scan"),
            minutes: 3,
        },
        Job {
            label: String::from("build"),
            minutes: 5,
        },
        Job {
            label: String::from("test"),
            minutes: 9,
        },
    ];

    // --8<-- [start:borrow]
    let read = || jobs[0].label.len();
    println!("label lengths: {:?}", read_twice(read));
    println!("first job: {}", jobs[0].label);

    let mut update = || {
        jobs[0].minutes += 1;
        jobs[0].minutes
    };
    println!("minute updates: {:?}", update_twice(&mut update));
    println!("first job minutes: {}", jobs[0].minutes);
    // --8<-- [end:borrow]

    // --8<-- [start:move]
    let batch_label = String::from("nightly");
    let read_owned = move || batch_label.len();
    println!("batch lengths: {:?}", read_twice(read_owned));

    let take_jobs = move || jobs;
    let finished = finish(take_jobs);
    println!("finished jobs: {}", finished.len());
    // --8<-- [end:move]
}
