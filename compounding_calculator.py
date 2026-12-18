roundthis = lambda x: round(x, 0)

def compounded_val(rd, r, t, convert_to=None):
    """
        rd: per_period_investment, recurring deposit (investment compounding time begins on the first investment day)
	r: percentage rate of return per period
	t: number of periods, number of times investment is to be made (one investment per period, principal is counted as the first investment.)
	convert_to: ["m"|"q"]
		m=monthly (accepts p=monthly SIP value, and r,t in yearly format)
		q=quarterly (accepts p=quarterly SIP value, and r,t in yearly format)
		
	e.g. monthly SIP calculator:
		p = monthly SIP value = 75000
		r = monthly average return (yearly average return / 12) = 13% per year / 12
		t = number of months (here one month is one investment period) = 20 years = 20*12 months
	
	>>> compounded_val(75000, 13/12, 20*12) = 995759.4
	>>> compounded_val(75000, 13, 20, "m") = 995759.4
    """
    if convert_to!=None:
        if convert_to.lower()=="m":
            r = r/12
            t = t*12
        elif convert_to.lower()=="q":
            r = r/4
            t = t*4

    # you can add more initial lumpsum if you want
    lpsm = 0
    # total starting investment
    ii_prev = lpsm
    total_invested = lpsm
    for ii in range(1, t+2):
        # updated value at THE END of ii-th period
        ii_val = ii_prev *(1+r/100)
        print(f"Principal investment by the end of month {ii:2d} = {roundthis(total_invested):,} | curent value = {roundthis(ii_val):,}") 
        ii_prev = ii_val + rd
        total_invested += rd
    return ii_val

def compounding_formula(rd, nominal_rate, t_years, deposit_at="start", inflation=None):

    months = t_years * 12

    # Step 1: Convert nominal annual rate to monthly nominal rate
    monthly_nominal = nominal_rate/12/100

    if inflation is not None:
        # Step 2: Compute real annual rate
        real_annual = (1 + nominal_rate/100) / (1 + inflation/100) - 1
        
        # Step 3: Convert real annual rate to monthly
        monthly_rate = real_annual / 12
    else:
        monthly_rate = monthly_nominal

    one_plus_r = 1 + monthly_rate

    # SIP formula (ordinary annuity)
    fv = rd * ((one_plus_r**months - 1) / monthly_rate)

    if deposit_at == "end":
        """Future value when payments are made at the end of each period (ordinary annuity)"""
        return fv
    else:
        """Future value when payments are made at the beginning of each period (annuity-due)"""
        return fv * one_plus_r

if __name__=="__main__":

 
    rd = 30_000
    cagr = 18
    inv_time = 5
    #my_computation = compounded_val(rd, cagr/12, inv_time*12) # everything is in monthly
    #my_computation = compounded_val(rd, 13, 20, convert_to="m") # passed deposit of monthly but handling yearly rates and time
    #my_computation = compounded_val(rd*12, 13, 20) #everything is in yearly

    print(f'{roundthis(compounding_formula(rd, cagr, inv_time, deposit_at="start")):,}')
    print(f'{roundthis(compounding_formula(rd, cagr, inv_time, deposit_at="end")):,}')

    print(f'Real value after {inv_time} years after adjusting for 7% inflation: {roundthis(compounding_formula(rd, cagr, inv_time, deposit_at="start", inflation=7)):,}')
    print(f'Real value after {inv_time} years after adjusting for 7% inflation: {roundthis(compounding_formula(rd, cagr, inv_time, deposit_at="end", inflation=7)):,}')
    
