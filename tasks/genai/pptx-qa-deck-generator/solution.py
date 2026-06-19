from pptx import Presentation
from pptx.util import Inches, Pt

TOPICS = [
    "Python list comprehensions",
    "Gradient descent optimization",
    "Transformer attention mechanism",
    "SQL window functions",
    "Docker container networking",
]

QA_PAIRS = [
    (
        "Q: What are Python list comprehensions and when should you use them?",
        "A: Python list comprehensions provide a concise way to create lists by applying an expression to each item in an iterable, optionally filtering with a condition. They are preferred over map/filter for readability and are faster than equivalent for-loops for simple transformations.",
    ),
    (
        "Q: What is gradient descent optimization and how does it work?",
        "A: Gradient descent is an iterative optimization algorithm that minimizes a loss function by updating model parameters in the direction opposite to the gradient. At each step, parameters are adjusted by the learning rate multiplied by the gradient, gradually converging to a local or global minimum.",
    ),
    (
        "Q: What is the transformer attention mechanism and why is it important?",
        "A: The transformer attention mechanism computes weighted sums of value vectors using similarity scores between query and key vectors. It allows models to focus on relevant parts of the input sequence regardless of distance, enabling parallelization and capturing long-range dependencies more effectively than RNNs.",
    ),
    (
        "Q: What are SQL window functions and how do they differ from GROUP BY?",
        "A: SQL window functions perform calculations across a set of rows related to the current row without collapsing them into a single output row, unlike GROUP BY aggregations. They use OVER() clauses with optional PARTITION BY and ORDER BY to define the window, enabling running totals, rankings, and moving averages.",
    ),
    (
        "Q: How does Docker container networking work?",
        "A: Docker container networking allows containers to communicate using virtual networks managed by Docker. By default, containers on the same bridge network can reach each other by container name. Docker supports bridge, host, overlay, and macvlan network drivers, each suited to different deployment scenarios.",
    ),
]


def create_deck(output_path: str = "qa_deck.pptx") -> None:
    prs = Presentation()

    # Use the 'Title and Content' layout (index 1 in the default blank theme)
    # Fall back to index 0 if needed
    layout = None
    for candidate in prs.slide_layouts:
        placeholders = {ph.placeholder_format.idx for ph in candidate.placeholders}
        if 0 in placeholders and 1 in placeholders:
            layout = candidate
            break
    if layout is None:
        layout = prs.slide_layouts[1]  # fallback

    for question, answer in QA_PAIRS:
        slide = prs.slides.add_slide(layout)

        # Populate title placeholder (idx 0)
        title_ph = None
        body_ph = None
        for ph in slide.placeholders:
            idx = ph.placeholder_format.idx
            if idx == 0:
                title_ph = ph
            elif idx == 1:
                body_ph = ph

        # Write question at run level into title
        if title_ph is not None:
            tf = title_ph.text_frame
            tf.clear()
            para = tf.paragraphs[0]
            run = para.add_run()
            run.text = question

        # Write answer at run level into body
        if body_ph is not None:
            tf = body_ph.text_frame
            tf.clear()
            para = tf.paragraphs[0]
            run = para.add_run()
            run.text = answer

    prs.save(output_path)
    print(f"Saved deck with {len(prs.slides)} slides to {output_path}")


if __name__ == "__main__":
    create_deck()
