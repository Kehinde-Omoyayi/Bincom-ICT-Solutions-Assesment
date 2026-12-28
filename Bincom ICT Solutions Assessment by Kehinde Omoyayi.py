import csv
import statistics
from collections import Counter
from html.parser import HTMLParser
from pathlib import Path
import random
import getpass


"""
NOTE: Due to the need of having to extract the data from the html file (python_class_question.html)
I will create some functions which purpose i will explain through comments.

1. FILE_FOLDER is majorly the folder where my code will be saved and where the html file exist at
instead of calling it as a file from my pc for usability by others.
NOTE: The python code and html file must be in the same folder.

2. HTML_FILE is the html file in the FILE_FOLDER

3. OUTPUT_FOLDER is where all generated file will be sent to

THANK YOU
"""

FILE_FOLDER = Path(__file__).resolve().parent
HTML_FILE = FILE_FOLDER / "python_class_question.html"

OUTPUT_FOLDER = FILE_FOLDER / "bincom_output"

WEEK_DAYS = ("MONDAY", "TUESDAY", "WEDNESDAY", "THURSDAY", "FRIDAY")


class StaffColourTableParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.rows = []
        self.row = None
        self.cell = None

    def handle_starttag(self, tag, attrs):
        if tag == "tr":
            self.row = []
        elif tag in ("td", "th"):
            if self.row is None:       
                self.row = []
            self.cell = []

    def handle_data(self, text):
        if self.cell is not None:
            self.cell.append(text)

    def handle_endtag(self, tag):
        if tag in ("td", "th") and self.cell is not None:
            self.row.append(" ".join("".join(self.cell).split()))
            self.cell = None
        elif tag in ("tr", "thead") and self.row is not None:
            if self.row:
                self.rows.append(self.row)
            self.row = None
            self.cell = None


html_text = HTML_FILE.read_text(encoding="utf-8", errors="replace")
table_parser = StaffColourTableParser()
table_parser.feed(html_text)
table_parser.close()

header_position = next(
    index for index, row in enumerate(table_parser.rows)
    if len(row) >= 2 and row[0].strip().upper() == "DAY"
    and row[1].strip().upper() == "COLOURS"
)
data = []

for row in table_parser.rows[header_position + 1:]:
    day = row[0].strip().upper()

    if day in WEEK_DAYS:
        colours = row[1].split(",")

        for colour in colours:
            colour = colour.strip().upper()

            if colour == "BLEW":  #this is due to a misspelling that occurred on Tuesday 
                colour = "BLUE"

            data.append((day, colour))


CSV_FILE = FILE_FOLDER / "staff_colour_data.csv"
with CSV_FILE.open("w", newline="", encoding="utf-8-sig") as csv_file:
    writer = csv.writer(csv_file)
    writer.writerow(["observation_id", "day", "colour"])

    for observation_id, (day, colour) in enumerate(data, start=1):
        writer.writerow([observation_id, day, colour])

# A short confirmation when the file has been created.
print(f"HTML file read: {HTML_FILE.name}")
print(f"Total colour observations extracted: {len(data)}")
print(f"Clean CSV created: {CSV_FILE}")


"""
NOTE: We now have the csv file, cleaned and ready for statistical analysis
--------------------------------------------------------------------
"""
# QUESTION 1 - 5

#opening the csv file back
with CSV_FILE.open("r", newline="", encoding="utf-8-sig") as csv_file:
    observations = list(csv.DictReader(csv_file))

colours = [row["colour"] for row in observations]
total_observations = len(colours)
colour_frequencies = Counter(colours)


daily_frequencies = {day: Counter() for day in WEEK_DAYS}
for observation in observations:
    daily_frequencies[observation["day"]][observation["colour"]] += 1

frequencies = list(colour_frequencies.values())
mean_frequency = statistics.mean(frequencies)
median_frequency = statistics.median(frequencies)
population_variance = statistics.pvariance(frequencies)
sample_variance = statistics.variance(frequencies)

#---------------------------------------------------------------------------

# this is to find the colour or colours whose frequencies are closest to the mean frequency.
smallest_mean_difference = min(
    abs(frequency - mean_frequency)
    for frequency in frequencies
)
colours_closest_to_mean = [
    colour for colour, frequency in colour_frequencies.items()
    if abs(frequency - mean_frequency) == smallest_mean_difference
]

print("\nBINCOM STAFF DRESS COLOUR ANALYSIS")
print("=" * 58)
print(f"Total observations: {total_observations}")
print(f"Number of colour categories: {len(colour_frequencies)}")

print("\nCOLOUR FREQUENCY SUMMARY")
print(f"{'COLOUR':<12}{'FREQUENCY':>12}{'PERCENTAGE':>14}")
print("-" * 38)
for colour, frequency in sorted(
    colour_frequencies.items(), key=lambda item: (-item[1], item[0])
):
    percentage = frequency / total_observations * 100
    print(f"{colour:<12}{frequency:>12}{percentage:>13.2f}%")

print("\n\nQUESTION 1: WHICH COLOUR IS THE MEAN COLOUR?")
print("A mean colour cannot be calculated because colours are categories, not numbers.")
print(f"Mean frequency across the colour categories: {mean_frequency:.2f}")
print(
    "Colour(s) closest to the mean frequency: "
    + ", ".join(sorted(colours_closest_to_mean))
)


#---------------------------------------------------------------------------------------

# To find the most frequently worn colour.
highest_frequency = max(frequencies)
most_worn_colours = sorted(
    colour for colour, frequency in colour_frequencies.items()
    if frequency == highest_frequency
)

print("\n\nQUESTION 2: WHICH COLOUR IS MOSTLY WORN THROUGHOUT THE WEEK?")
print("Answer: " + ", ".join(most_worn_colours))
print(
    f"Frequency: {highest_frequency} out of {total_observations} "
    f"({highest_frequency / total_observations * 100:.2f}%)"
)

#-----------------------------------------------------------------------------------


# To Find the colour labels whose counts equal the median category frequency.
colours_at_median_frequency = sorted(
    colour for colour, frequency in colour_frequencies.items()
    if frequency == median_frequency
)

# To Find the middle observation in the full list of 95 records.
if total_observations % 2:
    middle_positions = [(total_observations + 1) // 2]
else:
    middle_positions = [
        total_observations // 2,
        total_observations // 2 + 1
    ]

middle_observations = [
    observations[position - 1]
    for position in middle_positions
]

print("\n\nQUESTION 3: WHICH COLOUR IS THE MEDIAN?")
print("A median colour is not defined because colour categories have no natural order.")
print(f"Therefore the Median frequency across the colour categories: {median_frequency:g}")
print(
    "And the Colour(s) with the median frequency is : "
    + (", ".join(colours_at_median_frequency) if colours_at_median_frequency else "None")
)

print("\nBUT BY MIDDLE OBSERVATION")
print("Middle position:", middle_positions)

for position, observation in zip(middle_positions, middle_observations):
    print(
        f"Observation {position}: "
        f"{observation['colour']} ({observation['day']})"
    )

#-----------------------------------------------------------------------


# QUESTION 4: VARIANCE OF THE COLOURS

total_observations = sum(colour_frequencies.values())
frequency_values = list(colour_frequencies.values())

# 1. Alternative for categorical data: Gini-Simpson diversity measure.
categorical_variance = 1 - sum(
    (frequency / total_observations) * (frequency / total_observations)
    for frequency in frequency_values
)

# 2. Variance of the numerical colour frequencies.
population_variance = statistics.pvariance(frequency_values)
sample_variance = statistics.variance(frequency_values)

# 3. Variance of each colour's frequency across the five weekdays.
daily_variances = {
    colour: statistics.pvariance([
        daily_frequencies[day].get(colour, 0)
        for day in WEEK_DAYS
    ])
    for colour in colour_frequencies
}


print("\n\n")
print("=" * 65)
print("QUESTION 4: WHAT IS THE VARIANCE OF THE COLOURS?")
print("""
WHY ORDINARY VARIANCE CANNOT BE APPLIED DIRECTLY:

The dataset contains nominal categorical data because the observations
are colour names such as BLUE, RED, GREEN and WHITE.

Ordinary statistical variance requires numerical observations statistically. It
measures how far numerical values deviate from their arithmetic mean.

Colour names have no inherent numerical values or natural order.
For example, BLUE is not greater than RED, and GREEN is not less
than WHITE.

Therefore Assigning arbitrary numbers to the colours would produce misleading
variance results because changing those numbers would change the
variance without changing the actual data.

which indicate that, conventional variance cannot be calculated meaningfully
from the colour labels themselves.

But alternatively I will use various alternative statistical methods

ALTERNATIVE 1: GINI-SIMPSON CATEGORICAL DIVERSITY

Since the data is categorical, we use the Gini-Simpson measure.

It measures the probability that two independently selected
observations will belong to different colour categories.

A value closer to zero indicates that observations are concentrated
in fewer categories. A higher value indicates greater diversity.
""")

print(f"Categorical diversity (Gini-Simpson): {categorical_variance:.4f}")
print(f"Percentage diversity: {categorical_variance * 100:.2f}%")

print("""
ALTERNATIVE 2: VARIANCE OF COLOUR FREQUENCIES

Although variance cannot be calculated on the colour names, their
frequencies are numerical values.

We can therefore calculate how widely the observations are
distributed across the different colour categories.

Population variance measures the spread of all observed category
frequencies around their mean.

Sample variance applies a sample correction to those frequencies.
""")

print(f"Mean category frequency: {statistics.mean(frequency_values):.4f}")
print(f"Population variance: {population_variance:.4f}")
print(f"Sample variance: {sample_variance:.4f}\n")

for colour in sorted(colour_frequencies):
    print(f"{colour:<12}{daily_variances[colour]:>18.4f}")


# CONCLUSION: INTERPRETATION OF THE VARIANCE RESULTS

highest_daily_variance = max(daily_variances.values())

most_variable_colours = [
    colour for colour, variance in daily_variances.items()
    if variance == highest_daily_variance
]

lowest_daily_variance = min(daily_variances.values())

most_consistent_colours = [
    colour for colour, variance in daily_variances.items()
    if variance == lowest_daily_variance
]

most_worn_colour = max(
    colour_frequencies,
    key=colour_frequencies.get
)

print("\nSTATISTICAL CONCLUSION")
print("-" * 65)

print(f"""
1. CATEGORICAL DIVERSITY

The Gini-Simpson index is {categorical_variance:.4f}.
This indicates that there is approximately
{categorical_variance * 100:.2f}% probability that two independently
selected observations will belong to different colour categories.

This suggests considerable diversity in the colours worn by staff
throughout the observed week.

2. DISTRIBUTION OF COLOUR FREQUENCIES

The population variance is {population_variance:.4f}, while the
sample variance is {sample_variance:.4f}.

The population variance indicates that the colour frequencies are
not evenly distributed around their mean of
{statistics.mean(frequency_values):.2f} observations per category.

This is largely influenced by the dominance of {most_worn_colour},
which appeared {colour_frequencies[most_worn_colour]} times,
compared with less frequently recorded colours.

3. DAILY CONSISTENCY

The highest daily frequency variance is {highest_daily_variance:.4f},
recorded for {", ".join(most_variable_colours)}.

These colours experienced the greatest changes in their daily
frequencies across the five working days.

The lowest daily frequency variance is {lowest_daily_variance:.4f},
recorded for {", ".join(most_consistent_colours)}.

These colours had the most consistent daily frequencies.
""")
print("=" * 65)

#-------------------------------------------------------------------------------


# Probability of selecting is therefore RED = RED observations divided by all observations.
red_frequency = colour_frequencies.get("RED", 0)
red_probability = red_frequency / total_observations

print("\nQUESTION 5: WHAT IS THE PROBABILITY OF SELECTING RED?")
print(
    f"P(RED) = {red_frequency}/{total_observations} "
    f"= {red_probability:.4f} ({red_probability * 100:.2f}%)"
)


#-----------------------------------------------------------------------------------------


# QUESTION 6: POSTGRESQL DATABASE STORAGE
"""
NOTE: TO SAVE THE COLOUR AND FREQUENCY IN A POSTGRESDL DB WE HAVE TO DO EXTRA MANIPULATIONS  ..

The PostgreSQL storage requires a valid database connection.
If the connection fails, the program will report the problem
and continue executing the remaining sections.
"""

import getpass

DATASET_NAME = "bincom_staff_colours"

connection = None
cursor = None

print("\nQUESTION 6: POSTGRESQL DATABASE STORAGE")

try:
    import psycopg2

    # The Connection to the PostgreSQL database.
    connection = psycopg2.connect(
        host="localhost",
        database="bincom_analysis",
        user=input("Enter PostgreSQL username: "),
        password=getpass.getpass("Enter PostgreSQL password: "),
        port="5432"
    )

    cursor = connection.cursor()

    # Creating the table if it does not already exist.
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS bincom_colour_frequencies (
            dataset_name VARCHAR(100),
            colour VARCHAR(50),
            frequency INTEGER,
            percentage NUMERIC(6, 2),
            PRIMARY KEY (dataset_name, colour)
        )
    """)

    for colour, frequency in colour_frequencies.items():
        percentage = (frequency / total_observations) * 100
        cursor.execute("""
            INSERT INTO bincom_colour_frequencies
            (dataset_name, colour, frequency, percentage)
            VALUES (%s, %s, %s, %s)

            ON CONFLICT (dataset_name, colour)
            DO UPDATE SET
                frequency = EXCLUDED.frequency,
                percentage = EXCLUDED.percentage
        """, (
            DATASET_NAME,
            colour,
            frequency,
            round(percentage, 2)
        ))
    connection.commit()

    print("Colour frequencies successfully saved to PostgreSQL.")
    print(f"Total colour categories saved: {len(colour_frequencies)}")

except Exception as error:
    if connection is not None:
        connection.rollback()

    print("\nPOSTGRESQL STORAGE FAILED!")
    print("The colour data could not be saved to the database.")
    print(f"Reason: {error}")
    print("Please check your database name, username, password and connection.")
    print("The remaining Python program will continue executing.")

finally:
    # Close database resources whether the operation succeeds or fails because of the other questions
    if cursor is not None:
        cursor.close()

    if connection is not None:
        connection.close()

#---------------------------------------------------------------------------------------


# QUESTION 7: RECURSIVE SEARCH

def recursive_search(numbers, target, index=0):
    if index >= len(numbers):
        return -1

    if numbers[index] == target:
        return index

    return recursive_search(numbers, target, index + 1)

print("\nQUESTION 7: RECURSIVE NUMBER SEARCH")
print("Enter numbers separated by commas.")

try:
    numbers = [
        int(number.strip())
        for number in input("Enter your list: ").split(",")
    ]

    target = int(input("Enter the number to search for: "))

    result = recursive_search(numbers, target)

    if result == -1:
        print(f"{target} was not found in the list.")
    else:
        print(f"{target} was found at index {result}.")
        print(f"Position in the list: {result + 1}")

except ValueError:
    print("Invalid input. Please enter whole numbers only.")

#--------------------------------------------------------------------------


# QUESTION 8: RANDOM FOUR DIGIT BINARY NUMBER

binary_number = "".join(
    random.choice("01") for _ in range(4)
)
decimal_number = int(binary_number, 2)

print("\nQUESTION 8: BINARY TO DECIMAL CONVERSION")
print(f"Generated binary number: {binary_number}")
print(f"Decimal equivalent: {decimal_number}")

#-------------------------------------------------------------------------------


# QUESTION 9: SUM OF THE FIRST 50 FIBONACCI NUMBERS

first_number = 0
second_number = 1
fibonacci_numbers = []

for number in range(50):
    fibonacci_numbers.append(first_number)
    first_number, second_number = (
        second_number,
        first_number + second_number
    )
fibonacci_total = sum(fibonacci_numbers)

print("\nQUESTION 9: FIBONACCI SEQUENCE")
print("First 50 Fibonacci numbers:")
print(fibonacci_numbers)
print(f"\nSum of the first 50 Fibonacci numbers: {fibonacci_total:,}")

#-------------------------------------------------------------------------------


# BONUS QUESTION: BINARY SEQUENCE PATTERN
binary_input = "0101101011101011011101101000111"
output = []
consecutive_ones = 0

for digit in binary_input:
    if digit == "1":
        consecutive_ones += 1
        if consecutive_ones % 3 == 0:
            output.append("1")
        else:
            output.append("0")
    else:
        consecutive_ones = 0
        output.append("0")

binary_output = "".join(output)

print("\nBONUS QUESTION: BINARY SEQUENCE")
print("Input:         ", binary_input)
print("Expected:      ", "0000000000100000000100000000001")
print("Program output:", binary_output)

#-------------------------------------------------------------------------------------

print("\nTHANK YOU FOR YOUR TIME")
print(f"\nKEHINDE OMOYAYI (the name can also be googled for more insight)")
