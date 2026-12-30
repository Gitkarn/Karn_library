use std::io;
use std::num::NonZeroUsize;
use std::path::PathBuf;

#[path = "support/analyzer.rs"]
mod analyzer;

fn main() -> io::Result<()> {
    // --8<-- [start:input]
    let folder = PathBuf::from("examples/rust-advanced/parallel-file-analyzer/fixtures");
    let paths = [
        folder.join("beta.csv"),
        folder.join("alpha.csv"),
        folder.join("beta.csv"),
    ];
    let sequential = analyzer::sequential(&paths)?;
    assert_eq!(
        sequential.iter().map(|row| row.words).collect::<Vec<_>>(),
        [3, 3, 3]
    );
    // --8<-- [end:input]

    // --8<-- [start:compare]
    for count in [1, 2, 100] {
        let requested = NonZeroUsize::new(count).unwrap();
        let rows = analyzer::parallel(&paths, requested)?;
        assert_eq!(rows, sequential);
    }
    assert_eq!(sequential[0], sequential[2]);
    // --8<-- [end:compare]

    // --8<-- [start:reject]
    let missing = [paths[0].clone(), folder.join("missing.txt")];
    let result = analyzer::parallel(&missing, NonZeroUsize::new(2).unwrap());
    assert_eq!(result.unwrap_err().kind(), io::ErrorKind::NotFound);
    println!("matched={} missing=rejected", sequential.len());
    // --8<-- [end:reject]
    Ok(())
}
