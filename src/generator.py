import random
import secrets
from typing import List, Set

class SerialGenerator:
    def __init__(self):
        self.generated_serials: Set[str] = set()

    def generate_batch(
        self,
        count: int,
        length: int,
        delimiter_interval: int | None = None,
        delimiter_char: str = "-",
        prefix: str = "sn-",
        suffix: str = "",
        existing_serials: Set[str] | None = None
    ) -> List[str]:
        """
        Generates a batch of unique hexadecimal serial numbers.
        
        Args:
            count: Number of serials to generate
            length: Length of the random hex part (excluding prefix/suffix/delimiters)
            delimiter_interval: Insert delimiter every N characters
            delimiter_char: Character to use as delimiter
            prefix: String to prepend
            suffix: String to append
            existing_serials: Set of already generated serials to ensure uniqueness across batches
        """
        if existing_serials is None:
            existing_serials = set()
            
        new_batch: List[str] = []
        # Hex chars: 0-9, A-F
        hex_chars = "0123456789ABCDEF"
        
        # Safety check: max possible combinations
        # 16^length must be >= count + len(existing_serials)
        # If length is small, we might loop forever looking for unique ones
        max_combinations = 16 ** length
        if count + len(existing_serials) > max_combinations:
            raise ValueError(f"Cannot generate {count} unique serials of length {length}. Max combinations is {max_combinations}.")

        generated_count = 0
        
        while generated_count < count:
            # Generate random hex string
            # Using secrets for better randomness, though random is faster. 
            # For serials, crypto-secure isn't strictly required but good practice.
            # However, building string char by char is slow.
            # random.choices is faster.
            raw_serial_chars = random.choices(hex_chars, k=length)
            raw_serial = "".join(raw_serial_chars)
            
            if raw_serial in existing_serials:
                continue
                
            existing_serials.add(raw_serial)
            
            # Format with delimiters
            formatted_serial = raw_serial
            if delimiter_interval and delimiter_interval > 0:
                parts = []
                for i in range(0, len(raw_serial), delimiter_interval):
                    parts.append(raw_serial[i:i+delimiter_interval])
                formatted_serial = delimiter_char.join(parts)
            
            final_serial = f"{prefix}{formatted_serial}{suffix}"
            new_batch.append(final_serial)
            generated_count += 1
            
        return new_batch
