struct Ticket {
    label: String,
}

impl Drop for Ticket {
    fn drop(&mut self) {
        println!("closed {}", self.label);
    }
}

fn main() {
    let ticket = Ticket {
        label: String::from("pickup"),
    };
    let label = ticket.label;
    println!("{label}");
}
