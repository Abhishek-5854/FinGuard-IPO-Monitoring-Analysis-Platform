import re

# Test URL construction
company_url = "https://ipowatch.in/meesho-ipo-date-review-price-allotment-details/"
company_slug = company_url.split('/')[-2].replace('-ipo-date-review-price-allotment-details', '')
gmp_url = f"https://ipowatch.in/{company_slug}-ipo-gmp-grey-market-premium/"

print(f"Company URL: {company_url}")
print(f"Company Slug: {company_slug}")
print(f"GMP URL: {gmp_url}")
print(f"\nExpected: https://ipowatch.in/meesho-ipo-gmp-grey-market-premium/")