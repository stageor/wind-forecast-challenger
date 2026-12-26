import numpy
import pandas
import torch

# network is small, one thread is enough and does not disturb scikit-learn
torch.set_num_threads(1)

number_of_networks = 5
rounds_of_learning = 25
rows_in_step = 256
size_of_step = 0.0005


def make_clock_round(columns):
    # for network 23:00 and 00:00 must be neighbours, so clock becomes circle with two numbers
    round_columns = columns.copy()
    for name, full_circle in {"hour": 24, "weekday": 7, "day_of_year": 365.25}.items():
        angle = 2 * numpy.pi * round_columns[name] / full_circle
        round_columns[name + "_up"] = numpy.sin(angle)
        round_columns[name + "_right"] = numpy.cos(angle)
        round_columns = round_columns.drop(columns=name)
    return round_columns


def make_empty_network(number_of_columns):
    # dropout switches off 20 percent of numbers by chance, so network can not learn by heart
    return torch.nn.Sequential(
        torch.nn.Linear(number_of_columns, 128),
        torch.nn.ReLU(),
        torch.nn.Dropout(0.2),
        torch.nn.Linear(128, 64),
        torch.nn.ReLU(),
        torch.nn.Dropout(0.2),
        torch.nn.Linear(64, 1),
    )


def train_one_network(numbers, real_wind, start_number):
    torch.manual_seed(start_number)
    network = make_empty_network(numbers.shape[1])
    helper = torch.optim.AdamW(network.parameters(), lr=size_of_step, weight_decay=0.001)

    network.train()
    for round_number in range(rounds_of_learning):
        mixed_rows = torch.randperm(len(numbers))
        for first in range(0, len(mixed_rows), rows_in_step):
            rows = mixed_rows[first:first + rows_in_step]
            forecast = network(numbers[rows]).squeeze(1)
            miss = (forecast - real_wind[rows]).abs().mean()
            helper.zero_grad()
            miss.backward()
            helper.step()

    network.eval()
    return network


def train_team(learning_columns, real_wind):
    columns = make_clock_round(learning_columns)
    # network learns better when all columns have same size: average 0, spread 1
    # only simple numpy numbers and names go in model file, pandas tables open only with same packages
    average = columns.mean().to_numpy()
    spread = columns.std().to_numpy()
    numbers = torch.tensor((columns.to_numpy() - average) / spread, dtype=torch.float32)
    wind_in_gigawatt = torch.tensor(real_wind.to_numpy() / 1000, dtype=torch.float32)

    networks = []
    for start_number in range(1, number_of_networks + 1):
        networks.append(train_one_network(numbers, wind_in_gigawatt, start_number))
    column_names = [str(name) for name in columns.columns]
    return {"networks": networks, "column_names": column_names, "average": average, "spread": spread}


def ask_each_network(team, columns):
    round_columns = make_clock_round(columns)[team["column_names"]]
    numbers = torch.tensor(
        (round_columns.to_numpy() - team["average"]) / team["spread"], dtype=torch.float32
    )
    forecasts = pandas.DataFrame(index=columns.index)
    with torch.no_grad():
        for number, network in enumerate(team["networks"], start=1):
            forecasts[f"network {number}"] = network(numbers).squeeze(1).numpy() * 1000
    return forecasts


def ask_team(team, columns):
    return ask_each_network(team, columns).mean(axis=1)
