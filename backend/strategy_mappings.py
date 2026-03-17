# Mapping tables for Fund Valuation System

# ETF Linking Mapping: Connects OTC fund (e.g., 000311) to its target ETF (e.g., 510300)
ETF_LINKING_MAPPING = {
    "000311": "510300", # Huaxia HS300 Link -> HS300 ETF
    "005918": "159949", # Huaxia ChiNext Link -> ChiNext ETF
    # Add more mappings as needed
}

# Index Mapping: Connects index codes to data source symbols
INDEX_MAPPING = {
    "000300": "sh000300",
    "399006": "sz399006",
    "HSI": "^HSI", # yFinance symbol for Hang Seng Index
    "NDX": "^NDX", # yFinance symbol for Nasdaq 100
}

# ETF Tracking Index: For automatic discovery
ETF_TRACKING_INDEX = {
    "510300": "000300",
    "159915": "399006",
}
