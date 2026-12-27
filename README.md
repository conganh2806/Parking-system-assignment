# Console Parking System

Park a car, pick it up and pay, and export its parking history.

## Setup (Windows)

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install pytest
pip install -e .
```

## Run

```powershell
python -m parking_system.cli
```

Data is saved in `data/parking.json`. History files are written to `history/<car_identity>.txt`.
Both folders are created in the folder you run the command from.

## Test

```powershell
pytest -v
```

## Structure

| File | Responsibility |
|---|---|
| `pricing.py` | Rate table and price calculation |
| `validators.py` | Check and convert user input |
| `models.py` | Data classes |
| `repository.py` | Save and load JSON |
| `service.py` | Park, pickup and history rules |
| `cli.py` | Console menu |
| `exceptions.py` | All custom errors |

## Assumptions

The requirements do not cover these points, so these choices were made:

1. Partial hours are rounded up in each price band, on each day (both samples show this).
2. The max stay restarts every day and applies only to 08:00-17:00.
3. Check digit weights are 5, 4, 3, 2. A result of 11 becomes 0, and 10 is invalid.
4. Credit is used automatically before asking for a payment.
5. "Total payment" is the sum of all fees, which matches the sample file.
6. History shows only finished stays.
7. The leave time defaults to now. It can also be typed in, so the samples can be reproduced.
   A real system should not let the customer choose it.
8. The menu has an extra `exit` option.
9. In sample Case 2, the subtotals for Friday and Sunday are wrong (161.50 and 35.50 are correct).
   The total of 262.30 is right.
