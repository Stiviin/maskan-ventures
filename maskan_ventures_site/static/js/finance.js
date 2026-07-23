/* Finance & Investment Tool
 * Shared calculation engine for the loan/mortgage calculator and the land
 * appreciation / ROI estimator. Used by both the standalone /finance/ page
 * and the compact widget on property detail pages. Pure client-side math —
 * nothing here touches the server.
 */
(function (window) {
  "use strict";

  function toNumber(v) {
    var n = parseFloat(v);
    return isNaN(n) || !isFinite(n) ? 0 : n;
  }

  function formatKES(n) {
    if (!isFinite(n)) return "KES 0";
    var rounded = Math.round(n);
    return "KES " + rounded.toLocaleString("en-KE");
  }

  function formatPercent(n, digits) {
    if (!isFinite(n)) return "0%";
    return n.toFixed(digits === undefined ? 1 : digits) + "%";
  }

  function calcLoan(price, downPct, annualRatePct, years) {
    price = Math.max(0, toNumber(price));
    downPct = Math.min(100, Math.max(0, toNumber(downPct)));
    annualRatePct = Math.max(0, toNumber(annualRatePct));
    years = Math.max(0, toNumber(years));

    var downPayment = price * (downPct / 100);
    var principal = Math.max(0, price - downPayment);
    var months = Math.round(years * 12);
    var monthlyRate = annualRatePct / 100 / 12;

    var monthlyPayment = 0;
    if (months > 0) {
      if (monthlyRate === 0) {
        monthlyPayment = principal / months;
      } else {
        var factor = Math.pow(1 + monthlyRate, months);
        monthlyPayment = (principal * monthlyRate * factor) / (factor - 1);
      }
    }
    if (!isFinite(monthlyPayment)) monthlyPayment = 0;

    var totalPayment = monthlyPayment * months;
    var totalInterest = Math.max(0, totalPayment - principal);

    return {
      downPayment: downPayment,
      principal: principal,
      months: months,
      monthlyRate: monthlyRate,
      monthlyPayment: monthlyPayment,
      totalPayment: totalPayment,
      totalInterest: totalInterest,
    };
  }

  function remainingBalance(principal, monthlyRate, monthlyPayment, totalMonths, elapsedMonths) {
    var k = Math.min(Math.max(0, elapsedMonths), totalMonths);
    if (totalMonths <= 0) return 0;
    if (monthlyRate === 0) {
      return Math.max(0, principal - monthlyPayment * k);
    }
    var grown = principal * Math.pow(1 + monthlyRate, k);
    var paid = monthlyPayment * ((Math.pow(1 + monthlyRate, k) - 1) / monthlyRate);
    return Math.max(0, grown - paid);
  }

  function calcAppreciation(price, acres, appreciationPct, holdYears) {
    price = Math.max(0, toNumber(price));
    acres = Math.max(0, toNumber(acres));
    appreciationPct = toNumber(appreciationPct);
    holdYears = Math.max(0, toNumber(holdYears));

    var growth = Math.pow(1 + appreciationPct / 100, holdYears);
    var futureValue = price * growth;
    var totalGain = futureValue - price;
    var roiPct = price > 0 ? (totalGain / price) * 100 : 0;
    var futurePricePerAcre = acres > 0 ? futureValue / acres : null;

    return {
      futureValue: futureValue,
      totalGain: totalGain,
      roiPct: roiPct,
      futurePricePerAcre: futurePricePerAcre,
    };
  }

  function calcEquityOutcome(loan, appreciation, holdYears) {
    var elapsedMonths = Math.round(holdYears * 12);
    var balance = loan.months > 0
      ? remainingBalance(loan.principal, loan.monthlyRate, loan.monthlyPayment, loan.months, elapsedMonths)
      : 0;
    var equity = Math.max(0, appreciation.futureValue - balance);
    var cashInvested = loan.downPayment + (loan.monthlyPayment * Math.min(elapsedMonths, loan.months));
    var cashOnCashGainPct = cashInvested > 0 ? ((equity - cashInvested) / cashInvested) * 100 : 0;

    return {
      remainingLoanBalance: balance,
      projectedEquity: equity,
      cashInvested: cashInvested,
      cashOnCashGainPct: cashOnCashGainPct,
    };
  }

  window.MaskanFinance = {
    toNumber: toNumber,
    formatKES: formatKES,
    formatPercent: formatPercent,
    calcLoan: calcLoan,
    calcAppreciation: calcAppreciation,
    calcEquityOutcome: calcEquityOutcome,
    remainingBalance: remainingBalance,
  };
})(window);
