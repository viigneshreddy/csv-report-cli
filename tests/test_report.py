import pytest

from main import SalesReport

HEADER = "ORDERNUMBER,SALES,PRODUCTLINE\n"


def write_csv(tmp_path, body: str): # Helper function to create a temporary CSV file with the given body content for testing purposes
    path = tmp_path / "sales.csv" # Define the path for the temporary CSV file that will be created for testing purposes
    path.write_text(HEADER + body) # Write the header and the provided body content to the temporary CSV file
    return path


@pytest.fixture
def report(tmp_path):
    # Order 1 = 150, order 2 = 200; Cars = 300, Ships = 50
    return SalesReport(write_csv(tmp_path, "1,100,Cars\n1,50,Ships\n2,200,Cars\n")) # Create a temporary CSV file with sample sales data for testing


def test_total_sales(report):
    assert report.total_sales() == pytest.approx(350) # Total sales = 100 + 50 + 200 = 350 so check that the sum of all sales is correctly calculated

def test_average_order(report):
    assert report.avg_order_value() == pytest.approx(175)   # 350 / 2 orders


def test_top_product(report):
    assert report.top_product_line() == "Cars" # Cars have the highest total sales (100 + 200 = 300) compared to Ships (50)


def test_missing_file_raises(tmp_path):
    with pytest.raises(FileNotFoundError):
        SalesReport(tmp_path / "nope.csv") # Attempting to create a SalesReport with a non-existent file should raise FileNotFoundError


def test_empty_file_raises(tmp_path):
    path = tmp_path / "empty.csv" # Create a temporary CSV file that is empty to test handling of empty files
    path.write_text("") # Write an empty string to the file to simulate an empty CSV file scenario
    with pytest.raises(ValueError, match="no data rows"): # Expecting a ValueError to be raised with the message indicating that there are no data rows in the CSV file
        SalesReport(path) # Attempting to create a SalesReport with an empty file should raise ValueError indicating no data rows


def test_header_only_raises(tmp_path):  # Test that a CSV file containing only the header row and no data rows raises a ValueError
    with pytest.raises(ValueError, match="no data rows"):
        SalesReport(write_csv(tmp_path, "")) # Attempting to create a SalesReport with only the header row and no data rows should raise ValueError indicating no data rows


def test_bad_number_row_is_skipped(tmp_path, capsys): # Test that rows with invalid sales numbers are skipped and a warning is printed to stderr
    path = write_csv(tmp_path, "1,100,Cars\n2,abc,Ships\n") # Create a temporary CSV file with one valid row and one row with an invalid sales number
    report = SalesReport(path) # Initialize the SalesReport with the CSV file containing a bad number row
    assert report.total_sales() == pytest.approx(100) # Only the valid row should contribute to the total sales
    assert "skipped 1 row" in capsys.readouterr().err # Check that a warning about the skipped row is printed to stderr