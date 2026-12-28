# Bincom ICT Python Developer Assessment

## Project overview

This project analyses the colours worn by Bincom ICT staff from Monday to Friday. The source supplied for the assessment is an HTML page containing the weekday colour records and an additional binary sequence exercise.

I approached the task as a small data analysis workflow. The Python script reads the HTML page, extracts the colour observations, standardises the obvious spelling error, and writes one clean CSV file. The script then reads that CSV and uses it for the statistical analysis. It also includes the PostgreSQL task and the three programming exercises in Questions 7, 8 and 9.

The aim is to keep the work straightforward. The project does not create separate raw and cleaned CSV files. It creates one analysis ready file named `staff_colour_data.csv`.

## Files required

Keep the Python script and the original HTML page in the same folder.

```text
Bincom Assessment/
    bincom_complete_analysis.py
    python_class_question.html
    staff_colour_data.csv       # created when the script runs
```

The Python filename above is the suggested name. If your script has a different name, use that name in the run command.

## Requirements and setup

The project uses Python's standard library for HTML extraction, CSV creation, counting, statistical calculations, random number generation and the programming exercises.

Question 6 also requires PostgreSQL and the `psycopg2` driver.

Install the PostgreSQL driver from the terminal:

```bash
python -m pip install psycopg2-binary
```

To run the assessment, open a terminal in the project folder and execute:

```bash
python bincom_complete_analysis.py
```

The script reads `python_class_question.html`, creates or replaces `staff_colour_data.csv`, reads the CSV for analysis, prints the answers to the assessment questions and continues to the programming exercises. PostgreSQL storage is attempted in its own `try` block so a database connection problem does not prevent the remaining exercises from running.

## Data extraction and preparation

The HTML page contains five weekday records. Each weekday has 19 colour observations, giving 95 observations in total.

The Python script uses `HTMLParser` to read the table cells. It identifies the `DAY` and `COLOURS` headings, extracts the entries for Monday to Friday, and splits each comma separated colour list into individual observations.

The extracted observations are retained in the Python variable `data` as weekday and colour pairs. For example:

```python
data = [
    ("MONDAY", "GREEN"),
    ("MONDAY", "YELLOW"),
    ("MONDAY", "GREEN"),
    ("MONDAY", "BROWN"),
]
```

The script then writes those observations to `staff_colour_data.csv`. Each row represents one staff colour observation and contains an observation ID, the weekday and the colour label. The CSV is read back into Python before the statistical calculations are performed. This means the analysis uses the same clean file that is available for inspection in Excel or another data tool.

### Data cleaning decision

The source contains `BLEW` once on Tuesday. This is treated as an obvious spelling error and standardised to `BLUE` before analysis.

The source also contains `ARSH` once. I have left this value unchanged because the source does not confirm what the intended colour should be. Changing it to another colour without confirmation would introduce an assumption into the dataset. It is therefore counted as its own label and should be checked with the data owner if clarification is possible.

After standardising `BLEW` to `BLUE` and retaining `ARSH`, the dataset contains 95 observations across 11 distinct colour labels.

## Statistical analysis and answers

The analysis is based on the cleaned observations read from `staff_colour_data.csv`.

### Question 1: Which colour is the mean colour?

A mean colour cannot be calculated directly from these observations. Colour is nominal categorical data. The labels identify categories, but they do not have numerical values or a meaningful order. It would not make sense to add BLUE, RED and GREEN and divide the result by three.

As a useful numerical summary, I calculated the average frequency across the 11 recorded colour categories:

```text
Mean category frequency = Total observations / Number of colour categories
                         = 95 / 11
                         = 8.64
```

ORANGE and RED each occur 9 times. Their frequencies are the closest to the average category frequency of 8.64. They are the categories closest to the mean frequency, not a mathematical mean colour.

### Question 2: Which colour is mostly worn throughout the week?

The most frequently recorded colour is BLUE. This is the mode of the categorical observations.

| Measure | Result |
| --- | ---: |
| BLUE frequency | 31 |
| Total observations | 95 |
| BLUE share | 32.63% |

BLUE appears on all five working days. Its daily counts are 6 on Monday, 7 on Tuesday, 5 on Wednesday, 7 on Thursday and 6 on Friday.

### Question 3: Which colour is the median?

A median colour is not formally defined for nominal categories because colour labels have no natural order. Sorting colour names alphabetically or assigning arbitrary numbers to them would not create a meaningful median.

There are two useful numerical summaries in the analysis:

1. The median of the 11 category frequencies is 6. BROWN is the colour recorded exactly 6 times, so it is the category whose frequency equals the median category frequency.
2. There are 95 observations, so the middle position in the original source sequence is position 48. In the order in which the records appear in the HTML table, observation 48 is RED on Wednesday.

The second result is the middle record in the source order. It is not a median colour category. If the observations were rearranged, a different colour could occupy position 48. This distinction is important when interpreting nominal data.

### Question 4: What is the variance of the colours?

Ordinary variance cannot be calculated directly from colour names. Variance is based on numerical deviations from an arithmetic mean. Colour labels such as BLUE, RED and WHITE have no numerical scale or natural order. Assigning values such as BLUE = 1, RED = 2 and GREEN = 3 would be arbitrary. A different assignment could change the calculated variance even though the colour observations had not changed.

To examine variation in this categorical dataset, I used three complementary measures. They answer different questions and should not be treated as interchangeable.

#### Alternative 1: Gini Simpson categorical diversity

The Gini Simpson measure uses the proportion of observations in each colour category. It estimates the probability that two independent selections, made according to the observed colour proportions, will have different colour labels.

```text
Gini Simpson diversity = 1 - sum of squared colour proportions
                       = 0.8259
```

The result of 0.8259, or approximately 82.59%, indicates a high level of diversity across the recorded colour labels. In practical terms, two independent selections from this observed distribution have an estimated 82.59% chance of being different colours.

This is a categorical diversity measure, not ordinary arithmetic variance. It is used here because the original observations are nominal categories.

#### Alternative 2: Variance of the colour frequencies

Although the colour labels themselves cannot be used in an ordinary variance calculation, their frequencies are numerical. I therefore calculated the variance of the 11 category counts.

| Measure | Result |
| --- | ---: |
| Mean category frequency | 8.6364 |
| Population variance of category frequencies | 68.2314 |
| Sample variance of category frequencies | 75.0545 |

The population variance describes the spread of all 11 observed category frequencies around their mean. The sample variance applies the sample correction to the same frequency values. Since the purpose here is to describe all categories found in this week's dataset, the population variance is the more direct descriptive measure.

The relatively large spread is influenced by the difference between BLUE, with 31 observations, and the less frequent categories, including ARSH and BLACK, with one observation each.

#### Variance conclusion

The Gini Simpson result indicates that the observations are spread across a range of colour categories. The frequency variance shows that the categories are not equally represented, with BLUE occurring much more often than most other colours. The daily variance adds a different perspective by showing which colours changed most from one weekday to another.

For this assessment, the Gini Simpson measure is the alternative used to describe categorical diversity. The population variance of the category counts and the daily variances are supplementary calculations about numerical frequencies.

### Question 5: If a colour is chosen at random, what is the probability that it is RED?

There are 9 RED observations out of 95 total observations.

```text
P(RED) = Number of RED observations / Total observations
       = 9 / 95
       = 0.0947
       = 9.47%
```

The probability is approximately 9.47%, assuming each recorded observation is equally likely to be selected.


## Question 6: Save the colours and their frequencies in PostgreSQL

The PostgreSQL section saves one record for each colour category. It stores the dataset name, colour, frequency and percentage in a table named `bincom_colour_frequencies`.

The database used in the example is `bincom_analysis`, and the dataset identifier is `bincom_staff_colours`.

### Install the database driver

```bash
python -m pip install psycopg2-binary
```

### Create the database

The database itself must exist before Python connects to it. Create it once in PostgreSQL, for example:

```sql
CREATE DATABASE bincom_analysis;
```

The Python script creates the `bincom_colour_frequencies` table if it does not already exist. It uses the combination of `dataset_name` and `colour` as the primary key. If the same dataset is saved again, the existing frequency and percentage are updated instead of creating duplicate rows.

The connection uses the local PostgreSQL server on port `5432`. The user enters the PostgreSQL username and password when prompted. The password should not be hard coded into the script.

The database code is placed inside a `try` block. If the driver is unavailable, PostgreSQL is not running, the database name is wrong or the login details are incorrect, the script displays an error message. It rolls back an incomplete transaction and closes any open database resources. The rest of the assessment, including Questions 7 to 9, can continue.

## Question 7: Recursive search for a number entered by the user

The recursive search asks the user to enter a list of whole numbers separated by commas and then enter the number to find. The function checks the current list position. If it finds the target, it returns that index. If it reaches the end without finding the target, it returns `-1`.

```python
def recursive_search(numbers, target, index=0):
    if index >= len(numbers):
        return -1

    if numbers[index] == target:
        return index

    return recursive_search(numbers, target, index + 1)
```

For example, searching for `30` in `[10, 20, 30, 40, 50]` returns index `2`. Python uses zero based indexing, so index 2 is the third item in the list. The algorithm has linear time complexity, O(n), because it may need to inspect every value.

## Question 8: Generate a random four digit binary number and convert it to base 10

A binary number uses only the digits 0 and 1. The program generates a four character binary string and converts it to a decimal integer using Python's `int` function with base 2.

```python
import random

binary_number = "".join(random.choice("01") for _ in range(4))
decimal_number = int(binary_number, 2)

print("Binary number:", binary_number)
print("Decimal equivalent:", decimal_number)
```

For example, `1011` in base 2 is 11 in base 10. The binary value is kept as a string so that a generated value such as `0010` remains four digits before conversion.

## Question 9: Sum the first 50 Fibonacci numbers

The Fibonacci sequence starts with 0 and 1. Each following term is the sum of the two terms before it. For this assessment, I use the convention F0 = 0 and F1 = 1, then sum the first 50 terms, from F0 through F49.

```python
first_number = 0
second_number = 1
fibonacci_numbers = []

for _ in range(50):
    fibonacci_numbers.append(first_number)
    first_number, second_number = second_number, first_number + second_number

fibonacci_total = sum(fibonacci_numbers)
print(fibonacci_total)
```

The expected sum is:

```text
20,365,011,073
```

The starting convention is stated because some exercises number the first two terms as F1 and F2 rather than F0 and F1. The code above sums exactly 50 terms beginning with zero.

## Additional binary sequence exercise in the HTML page

The supplied HTML page contains an additional example beyond the nine listed requirements. It states that every third consecutive `1` should produce an output of `1`; all other positions produce `0`. The count resets when a `0` is encountered.

Input:

```text
0101101011101011011101101000111
```

Expected output:

```text
0000000000100000000100000000001
```

The following function reproduces the supplied output:

```python
def mark_every_third_consecutive_one(binary_input):
    output = []
    consecutive_ones = 0

    for bit in binary_input:
        if bit == "0":
            consecutive_ones = 0
            output.append("0")
        else:
            consecutive_ones += 1
            output.append("1" if consecutive_ones % 3 == 0 else "0")

    return "".join(output)
```

This interpretation matches the input and output example printed in the supplied HTML page.

## Summary of assessment answers

| Assessment question | Answer or result |
| --- | --- |
| 1. Mean colour | A mean colour is not defined for nominal data. Mean category frequency is 8.64; ORANGE and RED are closest to it. |
| 2. Most worn colour | BLUE, 31 observations or 32.63%. |
| 3. Median colour | A median colour is not defined for nominal data. Median category frequency is 6, matched by BROWN. The 48th source ordered observation is RED on Wednesday. |
| 4. Variance | Gini Simpson diversity: 0.8259. Population variance of category frequencies: 68.2314. Sample variance: 75.0545. Daily variances are listed above. |
| 5. Probability of RED | 9/95 = 9.47%. |
| 6. PostgreSQL | Saves colour frequencies and percentages to `bincom_colour_frequencies`. |
| 7. Recursive search | Searches a user supplied list and returns the first matching index, or `-1`. |
| 8. Binary conversion | Generates four binary digits and converts the value to base 10. |
| 9. Fibonacci sum | 20,365,011,073 for F0 through F49. |

## Final note

This assessment combines data extraction, data cleaning, descriptive statistics, categorical data interpretation, database storage and basic Python programming. The main statistical point is that colour is nominal categorical data. I have therefore avoided assigning arbitrary numbers to colour names and have used numerical summaries of the observed frequencies and a categorical diversity measure where appropriate.
