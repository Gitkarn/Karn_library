struct Job {
    label: String,
    minutes: u32,
}

// --8<-- [start:totals]
fn totals(jobs: &[Job]) -> (u32, u32) {
    let via_iterator = jobs
        .iter()
        .filter(|job| job.minutes >= 4)
        .map(|job| job.minutes)
        .sum();

    let mut via_loop = 0;
    for job in jobs {
        if job.minutes >= 4 {
            via_loop += job.minutes;
        }
    }
    (via_iterator, via_loop)
}
// --8<-- [end:totals]

fn main() {
    let mut jobs = vec![
        Job {
            label: String::from("format"),
            minutes: 2,
        },
        Job {
            label: String::from("deploy"),
            minutes: 7,
        },
    ];

    // --8<-- [start:adjust]
    for job in jobs.iter() {
        println!("{}: {}", job.label, job.minutes);
    }
    for job in jobs.iter_mut() {
        job.minutes += 2;
    }
    // --8<-- [end:adjust]

    let (via_iterator, via_loop) = totals(&jobs);
    assert_eq!((via_iterator, via_loop), (13, 13));
    println!("totals: {via_iterator}, {via_loop}");
    let (empty_iterator, empty_loop) = totals(&[]);
    assert_eq!((empty_iterator, empty_loop), (0, 0));
    println!("empty: {empty_iterator}, {empty_loop}");

    // --8<-- [start:consume]
    for job in jobs.into_iter() {
        let label: String = job.label;
        println!("owned: {label}");
    }
    // --8<-- [end:consume]
}
