struct Job {
    label: String,
    minutes: u32,
}

// --8<-- [start:totals]
fn iterator_total(jobs: &[Job], minimum: u32) -> u32 {
    jobs.iter()
        .filter(|job| job.minutes >= minimum)
        .map(|job| job.minutes)
        .sum()
}

fn loop_total(jobs: &[Job], minimum: u32) -> u32 {
    let mut total = 0;
    for job in jobs {
        if job.minutes >= minimum {
            total += job.minutes;
        }
    }
    total
}
// --8<-- [end:totals]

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

    // --8<-- [start:borrows]
    for job in jobs.iter() {
        println!("{}: {}", job.label, job.minutes);
    }
    for job in jobs.iter_mut() {
        job.minutes += 1;
    }
    println!("first updated: {}", jobs[0].minutes);
    // --8<-- [end:borrows]

    // --8<-- [start:lazy]
    let minimum = 6;
    let pipeline = jobs
        .iter()
        .filter(|job| {
            println!("filter {}", job.label);
            job.minutes >= minimum
        })
        .map(|job| {
            println!("map {}", job.label);
            job.minutes
        });
    println!("pipeline ready");
    let total: u32 = pipeline.sum();
    println!("pipeline total: {total}");
    // --8<-- [end:lazy]

    let via_loop = loop_total(&jobs, minimum);
    assert_eq!(total, iterator_total(&jobs, minimum));
    assert_eq!(total, via_loop);
    println!("loop total: {via_loop}");

    let empty: Vec<Job> = Vec::new();
    let empty_iterator = iterator_total(&empty, minimum);
    let empty_loop = loop_total(&empty, minimum);
    assert_eq!((empty_iterator, empty_loop), (0, 0));
    println!("empty totals: {empty_iterator}, {empty_loop}");

    // --8<-- [start:consume]
    for job in jobs.into_iter() {
        let label: String = job.label;
        println!("owned label: {label}");
    }
    // --8<-- [end:consume]
}
