import json
import pandas as pd

class StrategyEngine:
    """
    Engine to evaluate logical conditions of a trading strategy on a single candle.
    """
    def __init__(self):
        pass

    def evaluate_condition(self, candle_data: pd.Series, condition: dict) -> bool:
        """
        Evaluates a single condition (e.g., RSI > 50).
        Condition format: {"indicator": "RSI_14", "operator": ">", "value": 50}
        """
        indicator_key = condition.get("indicator")
        operator = condition.get("operator")
        value = condition.get("value")

        if indicator_key not in candle_data:
            # Handle case where indicator is not calculated or key is wrong
            print(f"Warning: Indicator {indicator_key} not found in candle data.")
            return False

        indicator_value = candle_data[indicator_key]

        if indicator_value is None or pd.isna(indicator_value):
            return False

        try:
            if operator == ">":
                return indicator_value > value
            elif operator == "<":
                return indicator_value < value
            elif operator == ">=":
                return indicator_value >= value
            elif operator == "<=":
                return indicator_value <= value
            elif operator == "==":
                return indicator_value == value
            elif operator == "!=":
                return indicator_value != value
            else:
                print(f"Error: Unknown operator {operator}")
                return False
        except Exception as e:
            print(f"Error evaluating condition: {e}")
            return False

    def evaluate_strategy_on_candle(self, candle_data: pd.Series, logic_config: dict) -> str or None:
        """
        Evaluates the full strategy logic on a single candle's data.
        Logic format: {"type": "AND", "conditions": [condition1, condition2, ...]}
        or: {"type": "OR", "conditions": [condition1, condition2, ...]}
        
        :param candle_data: A pandas Series representing a single candle (with calculated indicators).
        :param logic_config: The logical structure of the strategy.
        :return: "BUY", "SELL", or None
        """
        
        # The logic_config should contain two main branches: "buy_logic" and "sell_logic"
        buy_logic = logic_config.get("buy_logic")
        sell_logic = logic_config.get("sell_logic")

        # Evaluate Buy Logic
        if buy_logic and self._evaluate_logic_group(candle_data, buy_logic):
            return "BUY"

        # Evaluate Sell Logic
        if sell_logic and self._evaluate_logic_group(candle_data, sell_logic):
            return "SELL"

        return None

    def _evaluate_logic_group(self, candle_data: pd.Series, logic_group: dict) -> bool:
        """
        Recursively evaluates a group of conditions (AND/OR).
        """
        logic_type = logic_group.get("type", "AND").upper()
        conditions = logic_group.get("conditions", [])

        if not conditions:
            return False

        results = []
        for item in conditions:
            if "type" in item:
                # Nested logic group
                results.append(self._evaluate_logic_group(candle_data, item))
            else:
                # Single condition
                results.append(self.evaluate_condition(candle_data, item))

        if logic_type == "AND":
            return all(results)
        elif logic_type == "OR":
            return any(results)
        
        return False
