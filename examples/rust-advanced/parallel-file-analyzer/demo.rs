use std::io::{self, Write};
use std::num::NonZeroUsize;
use std::path::PathBuf;
use std::process::ExitCode;
use std::{env, thread};

#[path = "support/analyzer.rs"]
mod analyzer;

fn run() -> io::Result<()> {
    let mut args = env::args_os().skip(1).peekable();
    let sequential = args.next_if(|arg| arg == "--sequential").is_some();
    let requested = if !sequential && args.next_if(|arg| arg == "--workers").is_some() {
        args.next()
            .and_then(|value| value.to_str()?.parse::<NonZeroUsize>().ok())
            .ok_or_else(|| {
                io::Error::new(
                    io::ErrorKind::InvalidInput,
                    "--workers needs a positive integer",
                )
            })?
    } else {
        thread::available_parallelism().unwrap_or(NonZeroUsize::MIN)
    };
    args.next_if(|arg| arg == "--");
    let paths: Vec<_> = args.map(PathBuf::from).collect();
    if paths.is_empty() {
        return Err(io::Error::new(
            io::ErrorKind::InvalidInput,
            "usage: analyzer [--sequential | --workers N] [--] FILE...",
        ));
    }

    // --8<-- [start:publish]
    let rows = if sequential {
        analyzer::sequential(&paths)?
    } else {
        analyzer::parallel(&paths, requested)?
    };
    let mut output = io::stdout().lock();
    for (path, stats) in paths.iter().zip(rows) {
        writeln!(
            output,
            "{path:?}: bytes={} lines={} words={}",
            stats.bytes, stats.lines, stats.words
        )?;
    }
    // --8<-- [end:publish]
    Ok(())
}

fn main() -> ExitCode {
    match run() {
        Ok(()) => ExitCode::SUCCESS,
        Err(error) => {
            eprintln!("analyzer: {error}");
            ExitCode::FAILURE
        }
    }
}
