/* Reusable LocalBusiness JSON-LD & Share Payload Generator for Client Builds */
export function buildClientSchema({ name, address, telephone, url, serviceArea = "Howrah & Kolkata" }) {
  return {
    "@context": "https://schema.org",
    "@type": "LocalBusiness",
    name,
    address: {
      "@type": "PostalAddress",
      streetAddress: address,
      addressRegion: "WB",
      addressCountry: "IN"
    },
    telephone,
    areaServed: serviceArea,
    url
  };
}

export function buildMilestoneSummary(totalInr = 150000, advanceInr = 50000, revisions = 2) {
  const remaining = Math.max(0, totalInr - advanceInr);
  const mid = Math.round(remaining / 2);
  const finalPay = remaining - mid;
  return {
    totalInr,
    advanceInr,
    midInr: mid,
    finalInr: finalPay,
    revisionsIncluded: revisions
  };
}
