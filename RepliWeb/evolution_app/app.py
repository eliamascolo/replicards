
import random

from shiny import App, ui, render, reactive
from evo_sim_objects import Population, create


# --------------------------------------------------
# USER INTERFACE
#
# /!\ after updating this doc, run the following line before rendering with quarto
# shinylive export evolution_app evolution_export
# --------------------------------------------------


app_ui = ui.page_fluid(
    ui.h2("Evolutionary simulation"),
    ui.p(
        "Adjust the fitness and initial population size of each class, "
        "then run the simulation."
    ),

    # Parameters displayed horizontally at the top
    ui.layout_columns(
        ui.card(
            ui.card_header("Class A"),
            ui.input_numeric("A_size", "Initial population size:", value=8, min=1, step=1),
            ui.input_numeric("A_fitness", "Fitness:", value=5, min=1, step=1),
        ),
        ui.card(
            ui.card_header("Class B"),
            ui.input_numeric("B_size", "Initial population size:", value=8, min=1, step=1),
            ui.input_numeric("B_fitness", "Fitness:", value=4, min=1, step=1),
        ),
        ui.card(
            ui.card_header("Class C"),
            ui.input_numeric("C_size", "Initial population size:", value=8, min=1, step=1),
            ui.input_numeric("C_fitness", "Fitness:", value=3, min=1, step=1),
        ),
        col_widths=[4, 4, 4],
    ),

    # Run button below the parameters
    ui.div(
        ui.input_action_button(
            "run",
            "Run simulation",
            class_="btn-primary",
            width="180px"
        ),
        style="margin-top: 15px; margin-bottom: 20px;"
    ),

    # Plot takes the full width below
    ui.card(
        ui.card_header("Evolutionary dynamics"),
        ui.output_plot("evolution_plot", height="45vh")
    )
)



# --------------------------------------------------
# SERVER
# --------------------------------------------------

def server(input, output, session):

    @reactive.calc
    @reactive.event(input.run)
    def run_simulation():

        # Initialize population
        pop = Population(
            create('A', int(input.A_fitness()), int(input.A_size())) +
            create('B', int(input.B_fitness()), int(input.B_size())) +
            create('C', int(input.C_fitness()), int(input.C_size()))
        )

        # Population size (carrying capacity)
        N = pop.size

        # Evolution until fixation is reached
        while not pop.fixation:

            # Reproduction based on fitness
            pop_offspring = []

            for org in pop.organisms:
                pop_offspring += org.reproduce()

            parents_and_offspring = pop.organisms + pop_offspring

            # Maintain constant population size
            new_pop = random.sample(parents_and_offspring, N)

            # Update population
            pop.update(new_pop)

        return pop

    # Display evolutionary plot
    @output
    @render.plot
    def evolution_plot():

        pop = run_simulation()

        return pop.plot_evolution()


# --------------------------------------------------
# CREATE APPLICATION
# --------------------------------------------------

app = App(app_ui, server)
