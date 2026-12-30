use std::io;
use std::num::NonZeroUsize;
use std::path::PathBuf;

#[path = "support/analyzer.rs"]
mod analyzer;

fn main() -> io::Result<()> {
    let requested = NonZeroUsize::new(100).unwrap();
    // Q1: concurrency is bounded by both the number of files and the cap.
    assert_eq!(analyzer::worker_count(0, requested), 0);
    assert_eq!(analyzer::worker_count(2, requested), 2);
    assert_eq!(analyzer::worker_count(90, requested), 8);
    let folder = PathBuf::from("examples/rust-advanced/parallel-file-analyzer/fixtures");
    let paths = [
        folder.join("beta.csv"),
        folder.join("empty.csv"),
        folder.join("alpha.csv"),
    ];
    // Q2: bytes and words use different units.
    let first = analyzer::analyze(&paths[0])?;
    assert_eq!((first.bytes, first.lines, first.words), (12, 2, 3));
    // Q3: even an empty file has one row.
    let rows = analyzer::parallel(&paths, requested)?;
    assert_eq!(rows[1].bytes, 0);
    // Q4: collect by input index and compare using a sequential read.
    assert_eq!(rows, analyzer::sequential(&paths)?);
    // Q5: select the first I/O error in input order after joins.
    let bad = [
        folder.join("first-missing.txt"),
        folder.join("second-missing.txt"),
    ];
    let error = analyzer::parallel(&bad, requested).unwrap_err();
    assert!(error.to_string().contains("first-missing.txt"));
    println!("analyzer checks passed");
    Ok(())
}
