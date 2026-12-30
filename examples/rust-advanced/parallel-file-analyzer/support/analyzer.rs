use std::io;
use std::num::NonZeroUsize;
use std::path::{Path, PathBuf};
use std::{fs, thread};

#[derive(Debug, PartialEq, Eq)]
pub struct Stats {
    pub bytes: usize,
    pub lines: usize,
    pub words: usize,
}

// --8<-- [start:analyze]
pub fn analyze(path: &Path) -> io::Result<Stats> {
    let text = fs::read_to_string(path)
        .map_err(|error| io::Error::new(error.kind(), format!("{path:?}: {error}")))?;
    Ok(Stats {
        bytes: text.len(),
        lines: text.lines().count(),
        words: text.split_whitespace().count(),
    })
}
// --8<-- [end:analyze]

pub fn sequential(paths: &[PathBuf]) -> io::Result<Vec<Stats>> {
    paths.iter().map(|path| analyze(path)).collect()
}

const MAX_WORKERS: usize = 8;

// --8<-- [start:worker_limit]
pub fn worker_count(files: usize, requested: NonZeroUsize) -> usize {
    files.min(requested.get()).min(MAX_WORKERS)
}
// --8<-- [end:worker_limit]

// --8<-- [start:parallel]
pub fn parallel(paths: &[PathBuf], requested: NonZeroUsize) -> io::Result<Vec<Stats>> {
    let workers = worker_count(paths.len(), requested);
    thread::scope(|scope| {
        let mut handles = Vec::with_capacity(workers);
        let mut spawn_result = Ok(());
        for offset in 0..workers {
            let worker = thread::Builder::new().spawn_scoped(scope, move || {
                paths
                    .iter()
                    .enumerate()
                    .skip(offset)
                    .step_by(workers)
                    .map(|(index, path)| (index, analyze(path)))
                    .collect::<Vec<_>>()
            });
            match worker {
                Ok(handle) => handles.push(handle),
                Err(error) => {
                    spawn_result = Err(error);
                    break;
                }
            }
        }

        // Join every started worker, including after a spawn failure or panic.
        let mut indexed = Vec::with_capacity(paths.len());
        for handle in handles {
            match handle.join() {
                Ok(batch) => indexed.extend(batch),
                Err(_) if spawn_result.is_ok() => {
                    spawn_result = Err(io::Error::other("worker panicked"));
                }
                Err(_) => {}
            }
        }
        spawn_result?;
        indexed.sort_unstable_by_key(|(index, _)| *index);
        indexed.into_iter().map(|(_, result)| result).collect()
    })
}
// --8<-- [end:parallel]
