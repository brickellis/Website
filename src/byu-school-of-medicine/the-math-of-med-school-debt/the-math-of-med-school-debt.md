---
title: The Math of Medical School Debt
date: November 20, 2026
---

The mathematics of debt are not intuitive, and it is easy to accept future debt in exchange for immediate financial flexibility. The interest on that debt is not often fully calculated, and the obligations of that debt are not fully understood.

When comparing medical schools, cost should not be determined based purely on the sticker price of tuition. The estimated accrued interest on that tuition-based debt must be included.

## Calculating Interest

We will begin by calculating simple interest, used by federal unsubsidized loans. Then, we will adjust the formula to include the origination fee. Lastly, we will discuss making payments on the loan.

### The Basic Formula

The basic formula for Accrued Interest ($A$) is based on the  
~Principal: The initial size of the loan ($P$)  
~Interest rate ($r$)  
~Time accruing interest ($t$)

$$A = P \times r \times t$$

For example, the accrued interest on a  
~\$10,000 loan ($P$)  
~At an 8.07%[^1] interest rate ($r$)  
~Accruing interest for three years ($t$) is:
$$\begin{aligned} A &= \$10,000 \times 0.0807 \times 3 \\ &= \$2,421  \end{aligned}$$

This formula only shows one loan, which is not how medical students pay their tuition. They actually are given a loan every semester, which we will simplify to one per year. Since federal unsubsidized loans begin accruing interest the moment the money is disbursed, the loans accrue interest for different lengths of time.

After four years of medical school, the loans accrued interest for the following amounts of time:

|Year 1 Loan|$t=4 \text{ years}$|
|Year 2 Loan|$t=3 \text{ years}$|
|Year 3 Loan|$t=2 \text{ years}$|
|Year 4 Loan|$t=1 \text{ year}$|

Those loans accrued the following interest:

$$
\begin{aligned}
A &=&& P \times r \times t \\\\
&=&& (\$10,000 \times 0.0807 \times 4) \; + \\
&&& (\$10,000 \times 0.0807 \times 3) \; + \\
&&& (\$10,000 \times 0.0807 \times 2) \; + \\
&&& (\$10,000 \times 0.0807 \times 1) \\\\
&=&& \phantom{(}\$10,000 \times 0.0807 \times (4+3+2+1)\phantom{)} \\
&=&& \phantom{(}\$10,000 \times 0.0807 \times 10\phantom{)} \\
&=&& \phantom{(}\$8,070\phantom{)} \\
\end{aligned}
$$

By graduation, \$40,000 of tuition-based loans accrued \$8,070 of additional debt.

### With the Origination Fee

When a federal loan is taken, a fee is charged and taken from the money loaned. In practice, this means students must take out a loan slightly larger than the amount they actually need.

The principal including the origination fee ($P_{o}$) is based on the  
~Principal ($P$)  
~Origination fee ($o$)

$$P_{o} = \frac{P}{1 - o}$$

For example, the principal ($P_o$) needed for an  
~\$10,000 loan ($P$)  
~With a 1.057%[^1] origination fee ($o$) is:
$$\begin{aligned} P_{o} &= \frac{\$10,000}{1 - 0.01057} \\\\ &= \$10,107 \end{aligned}$$

The origination fee added \$107 of debt to the loan, debt which can also accrue interest.

The revised formula becomes:

$$
\begin{aligned}
A &=&& P_o \times r \times t \\\\
&=&& \frac{\$10,000}{1 - 0.01057} \times r \times t \\\\
&=&& (\$10,107 \times 0.0807 \times 4) \; + \\
&&& (\$10,107 \times 0.0807 \times 3) \; + \\
&&& (\$10,107 \times 0.0807 \times 2) \; + \\
&&& (\$10,107 \times 0.0807 \times 1) \\\\
&=&& \phantom{(}\$10,107 \times 0.0807 \times (4+3+2+1)\phantom{)} \\
&=&& \phantom{(}\$10,107 \times 0.0807 \times 10\phantom{)} \\
&=&& \phantom{(}\$8,156 \phantom{)} \\
\end{aligned}
$$

The accrued interest without the fees was \$8,070.  
The origination fees accrued \$86 of interest.

### With Payments

Federal loans have a six-month grace period after graduation before payments are required. Thus, most med students begin paying off their loans during residency.

However, the loans accrue interest during the grace period:

$$
\begin{aligned}
A &= (\$10,107 \times 4) \times 0.0807 \times 0.5 \\
&= \$1,631
\end{aligned}
$$

The total debt ($D$) when payments begin is:

$$
\begin{aligned}
D &= (P_o \times 4) + A \\
&= (\$10,107 \times 4) + (\$8,156 + \$1,631) \\
&= \$50,215
\end{aligned}
$$

Before a med student can begin paying off the principal, they must first pay off its accrued interest. All of the payments in the beginning will go towards paying off the interest. Once the interest is paid off, the rest of the payments will go towards:
~1. Paying off the interest accrued since the last payment.
~2. Paying off the principal.

Since the accrued interest is based on the principal, the rate the loan accrues interest only decreases once all of the accrued interest is paid off and the payments start shrinking the principal.

The math behind paying off this debt is complicated due to the fact that only a portion of the debt (the principal) accrues interst. It suffices to say that paying off those loans in ten years requires 120 monthly payments of $\$599.58$.  
$\$599.58 \times 120 = \$71,950$: the total paid for the original $\$40,000$ loan.

### Comparing Schools

Let's compare schools with tuition at every \$10,000 increment up to \$50,000.

|Loans|Total Loans|Monthly Payment|Interest & Fees|Total|
|\$10,000|\$40,000|\$600|\$31,950|\$71,950|
|\$20,000|\$80,000|\$1,199|\$63,902|\$143,902|
|\$30,000|\$120,000|\$1,799|\$95,844|\$215,844|
|\$40,000|\$160,000|\$2,398|\$127,795|\$287,795|
|\$50,000|\$200,000|\$2,998|\$159,744|\$359,744|

Each additional \$10,000 in yearly tuition debt
~Increases the principal by \$40,000 (simple math)
~Increases the monthly payment to be debt-free ten years after repayment begins by about \$600
~Increases the total paid in interest and fees by about \$31,950
~Increases the total amount paid by about \$71,950

The actual logistics of debt are much more complicated than this, but the rough approximations are good. When deciding between schools, ask yourself if the school charging $10,000 more a year is worth paying an additional \$71,950 over the next fourteen and a half years.

[^1]: The rates for Federal Direct Unsubsidized Loans for graduate and professional students are currently an 8.07% interest rate and a 1.057% origination fee. Also note that these rates change yearly, so each loan can have different rates.

### BYU

BYU's School of Medicine lists tuition at \$25,000 for members of the Church of Jesus Christ of Latter-Day Saints and \$50,000 otherwise.

Compare it to other accredited MD programs and you will see how remarkable that is.

BYU's inaugural class will comprise sixty students. [Here](https://medicine.byu.edu/admissions/how-to-apply){new} is the link to the application.
