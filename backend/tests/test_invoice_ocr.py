import unittest

from apps.bmr.invoice_ocr import parse


class ReferenceInvoiceParsingTests(unittest.TestCase):
    def test_sales_invoice_issued_by_our_company_is_sales(self):
        text = """CMHP PHARMACEUTICAL LIMITED
GSTIN: 24AAICC9380N1Z2
TAX INVOICE
Invoice No: CMHP-S-101
Invoice Date: 18/12/2026
BILL TO
ABC MEDICAL STORES
GSTIN: 24ABCDE1234F1Z5
HSN/SAC Description Qty Rate Tax Amount
3004 Medicine 1 PCS 1000 180 1180
IGST 18% 180
"""
        result = parse(text, avg_score=1.0, own_company_names=("CMHP", "CMHP PHARMACEUTICAL LIMITED"))

        self.assertEqual(result["kind"], "Sales")
        self.assertEqual(result["party"], "ABC MEDICAL STORES")

    def test_purchase_invoice_with_our_company_as_buyer_is_purchase(self):
        text = """MADHAV ENTERPRISES
GSTIN: 27RSTPS2055H1ZR
TAX INVOICE
Invoice No: 00374
Invoice Date: 18/12/2026
BILL TO
CMHP PRIVATE LIMITED
GSTIN: 24AAICC9380N1Z2
"""
        result = parse(text, avg_score=1.0, own_company_names=("CMHP", "CMHP PHARMACEUTICAL LIMITED"))

        self.assertEqual(result["kind"], "Purchase")
        self.assertEqual(result["party"], "MADHAV ENTERPRISES")

    def test_scanned_interstate_purchase_invoice(self):
        text = """TAXINVOICE ORIGINALFORRECIPIENT
MADHAVENTERPRISES
Invoice No.   InvoiceDate   Due Date
00374   18/12/2026   25/12/2026
GSTIN:   Mobile:
27RSTPS2055H1ZR   7069815716
BILLTO   SHIPTO
CMHPPRIVATELIMITED   CMHPPRIVATELIMITED
GSTIN:24AAICC9380N1Z2 Place of Supply:Gujarat
S.NO.   ITEMS   HSN   QTY.   RATE   TAX   AMOUNT
1   tij 25mmsolventinkcartridge   8443   2PCS   3,250   1,170   7,670
(18%)
TOTAL   2   1,170   7,670
HSN/SAC   Taxable Value   IGST   TotalTaxAmount
Rate   Amount
8443   6,500 18%   1,170   1,170
"""
        result = parse(text, avg_score=0.988)

        self.assertEqual(result["kind"], "Purchase")
        self.assertEqual(result["number"], "00374")
        self.assertEqual(result["date"], "2026-12-18")
        self.assertEqual(result["supplier"], "MADHAV ENTERPRISES")
        self.assertEqual(result["gstin"], "27RSTPS2055H1ZR")
        self.assertEqual(result["tax"], "IGST")
        self.assertEqual(result["total"], "7670")
        self.assertEqual(result["items"], [{
            "name": "tij 25mm solvent ink cartridge",
            "qty": "2",
            "rate": "3250",
            "gst": "18",
            "hsn": "8443",
            "unit": "PCS",
        }])

    def test_digital_local_purchase_invoice(self):
        text = """VEER PACKAGING & SOLUTION
GSTIN : 24BJRPP0860N1ZM
396
23/11/2026
Tax Invoice
Invoice No.
Invoice Date
:
:
:
Details of Receiver | Billed to:
Name CMHP PVT LTD
GSTIN
24AA1CC9380N1Z2
SN Description HSN/SAC GST Rate Quantity MOU Rate Amount
1 HITTAR CABLE 8422 18.00% 2 NOS 400 800.00
2 LS-1 LEAVER 8422 18.00% 1 PCS 150 150.00
3 SERVICE CHARGE 998717 18.00% 1 NOS 800 800.00
CGST 157.50
SGST 157.50
2065.00
** Net Bill Amount **
Rupees Two Thousand Sixty Five Only.
"""
        result = parse(text, avg_score=1.0)

        self.assertEqual(result["kind"], "Purchase")
        self.assertEqual(result["number"], "396")
        self.assertEqual(result["date"], "2026-11-23")
        self.assertEqual(result["party"], "VEER PACKAGING & SOLUTION")
        self.assertEqual(result["customer"], "CMHP PVT LTD")
        self.assertEqual(result["gstin"], "24BJRPP0860N1ZM")
        self.assertEqual(result["tax"], "Local")
        self.assertEqual(result["total"], "2065.00")
        self.assertEqual(len(result["items"]), 3)
        self.assertEqual(
            [(item["name"], item["qty"], item["rate"], item["gst"], item["hsn"])
             for item in result["items"]],
            [
                ("HITTAR CABLE", "2", "400", "18", "8422"),
                ("LS-1 LEAVER", "1", "150", "18", "8422"),
                ("SERVICE CHARGE", "1", "800", "18", "998717"),
            ],
        )

    def test_cmhp_pune_sales_invoice_extracts_tax_and_packing(self):
        text = """TAX INVOICE
GSTIN: 24AAICC9380N1Z2 Company Pan No: AAICC9380N
Invoice No: I/26-27/128
Invoice Date: 23.11.2026
Reverse Charge (Y/N): N
Consignee
Name: Homoeo Marketing LLP Buyer ( if other than consignee)
GSTIN: 27AALFH0573L1Z1
Product Description Pkg HSN code Batch No Qty Rate Amount Taxable Value IGST Rate Amount Total
1 CAL HOMOEO 25GM 30049014 HM2616 3024 23 69552 69552 5 3477.6 73029.6
2 CONSTILAX 25GM 30049014 HM2617 3024 24 72576 72576 5 3628.8 76204.8
3 ME - FIT COMBI KIT 30049014 HM2618 1560 48 74880 74880 5 3744 78624
4 COUGH HOMOEO 100ML 30049014 HM2619 1512 23 34776 34776 5 1738.8 36514.8
Total Amt before Tax 251784
Postage & Packing 1000
Add : IGST 12639.2
Rounding Off ( - ) 0.2
Total Amount: 265423.00
For CMHP Private Limited
"""
        result = parse(text, avg_score=1.0,
                       own_company_names=("CMHP", "CMHP PRIVATE LIMITED"))

        self.assertEqual((result["kind"], result["number"], result["date"]),
                         ("Sales", "I/26-27/128", "2026-11-23"))
        self.assertEqual(result["party"], "Homoeo Marketing LLP")
        self.assertEqual(result["gstin"], "27AALFH0573L1Z1")
        self.assertEqual(result["round_off"], "-0.2")
        self.assertEqual(result["total"], "265423.00")
        self.assertEqual(len(result["items"]), 5)
        self.assertEqual([(row["hsn"], row["gst"]) for row in result["items"][:4]],
                         [("30049014", "5")] * 4)
        self.assertEqual(result["items"][-1], {
            "name": "Postage & Packing", "qty": "1", "rate": "1000",
            "gst": "5", "unit": "NOS", "charge": True,
        })

    def test_cmhp_andheri_sales_invoice_does_not_silently_misclassify(self):
        text = """TAX INVOICE
GSTIN: 24AAICC9380N1Z2
Invoice No: I/26-27/129
Invoice Date: 23.11.2026
Consignee
Name: Homoeo Marketing LLP Buyer ( if other than consignee)
GSTIN: 27AALFH0573L1Z1
Product Description Pkg HSN code Batch No Qty Rate Amount Taxable Value IGST Rate Amount Total
1 ME - FIT COMBI KIT 30049014 HM2618 1440 48 69120 69120 5 3456 72576
2 COUGH HOMOEO 100ML 30049014 HM2619 1512 23 34776 34776 5 1738.8 36514.8
Total Amt before Tax 103896
Postage & Packing 700
Add : IGST 5229.8
Rounding Off ( + ) 0.2
Total Amount: 109826.00
For CMHP Private Limited
"""
        result = parse(text, avg_score=1.0,
                       own_company_names=("CMHP", "CMHP PRIVATE LIMITED"))

        self.assertEqual(result["kind"], "Sales")
        self.assertEqual(result["party"], "Homoeo Marketing LLP")
        self.assertEqual(result["gstin"], "27AALFH0573L1Z1")
        self.assertEqual(result["round_off"], "0.2")
        self.assertEqual(result["total"], "109826.00")
        self.assertEqual(len(result["items"]), 3)
        self.assertEqual([row["gst"] for row in result["items"]], ["5", "5", "5"])

    def test_reverse_charge_note_is_exposed_for_manual_review(self):
        text = """GSTINVOICE Original for Buyer
NENSHIHEALTHCARE GSTIN:24AKRPB8804E1ZA InvoiceNo ：T1173 Dt.30-07-2026
Name&AddressofBuyer(Billedto): Name&AddressofConsignee(Shippedto): PlaceofSupply:24-GUJARAT
Name :CMHPPRIVATELIMITED Name :CMHPPRIVATELIMITED L.R.No ：
GSTIN ：24AAICC9380N1Z2
Sr DescriptionGoods Packing HSN Batch Mfg. Exp. MRP Qty Free Rate (RS) Transaction Discount Taxable GST Rate Amount
Date Date. Value % Amount Desc % RS
1. DISODIUMEDTA 29212100 28 3/26 2/31 0.00 25 0 240.00 6000.00 0.00 6000.00 SGST 9.00 540.00
MAKE:TRIMURTI CGST 9.00 540.00
2. ACESULFAMEKPOTASSIUM 29349900 202602193 2/26 2/31 0.00 2 0 1025.00 2050.00 0.00 2050.00 SGST 9.00 184.50
MAKE:ANHUIJINHE CGST 9.00 184.50
3. CITRICACIDANYHYDRATE 29181400 6AX2603050 3/26 2/29 0.00 25 0 125.00 3125.00 0.00 3125.00 SGST 9.00 281.25
MAKE : CGST 9.00 281.25
4. METHYLSALICYLATEIP 29182310 V7692 7/26 6/31 0.00 105 0 305.00 32025.00 0.00 32025.00 SGST 9.00 2882.25
MAKE:ALTALABLTD CGST 9.00 2882.25
5. BRONOPOL IP 29420090 BN46926 6/26 5/31 0.00 12 0 630.00 7560.00 0.00 7560.00 SGST 9.00 680.40
MAKE: SUHEKA CGST 9.00 680.40
Total Amount 50760.00
TotalTaxableAmount 50760.00 Total CGST 4568.40 TotalSGST 4568.40
For NENSHI HEALTHCARE   TSC 0.1 % 0.00
Net Amount 59897.00
TAXISPAYBLEONREVERSECHARGE.
"""
        result = parse(text, own_company_names=("CMHP", "CMHP PRIVATE LIMITED"))

        self.assertEqual(result["kind"], "Purchase")
        self.assertEqual(result["number"], "T1173")
        self.assertEqual(result["date"], "2026-07-30")
        self.assertEqual(result["gstin"], "24AKRPB8804E1ZA")
        self.assertTrue(any("reverse charge" in warning.lower() for warning in result["warnings"]))

    def test_nenshi_purchase_extracts_pharma_rows_and_flags_rcm(self):
        text = """GST INVOICE Original for Buyer
NENSHIHEALTHCARE GSTIN:24AKRPB8804E1ZA Invoice No :T1173 Dt.30-07-2026
Website:www.nenshi.co E-Mail:raw.nenshi@gmail.com
Name &Address of Buyer(Billed to):
Name : CMHP PRIVATELIMITED Name &Address of Consignee
GSTIN :24AAICC9380N1Z2
Sr Description Goods Packing HSN Batch Mfg. Exp. MRP Qty Free Rate (RS) Transaction Value Discount % Taxable Amount GST Desc Rate % Amount RS
Datel Date.
1. DI SODIUM EDTA 29212100 28 3/26 2/31 0.00 25 0 240.00 6000.00 0.00 6000.00 SGST 9.00 540.00
MAKE : TRIMURTI CGST 9.00 540.00
2. ACESULFAMEKPOTASSIUM 29349900 202602193 2/26 2/31 0.00 2 1025.00 2050.00 0.00 2050.00 SGST 9.00 184.50
MAKE : ANHUI JINHE CGST 9.00 184.50
3. CITRICACIDANYHYDRATE 29181400 6AX2603050 3/26 2/29 0.00 25 0 125.00 3125.00 0.00 3125.00 SGST 9.00 281.25
MAKE : CGST 9.00 281.25
4 METHYL SALICYLATE IP 29182310 V7692 7/26 6/31 0.00 105 305.00 32025.00 0.00 32025.00 SGST 9.00 2882.25
MAKE:ALTA LAB TD CGST 9.00 2882.25
5. BRONOPOLIP 29420090 BN46926 6/26 5/31 0.00 12 630.00 7560.00 0.00 7560.00 SGST 9.00 680.40
MAKE:SUHEKA CGST 9.00 680.40
Total Amount 50760.00
Total Taxable Amount 50760.00
Total CGST 4568.40
Total SGST 4568.40
Net Amount 59897.00
For NENSHI HEALTHCARE
OUR RESPONSIBILITY CEASES AS SOON AS THE GOODS LEAVES OUR PREMISES.
TAXISPAYBLEONREVERSECHARGE.
"""
        result = parse(text, avg_score=0.97,
                       own_company_names=("CMHP", "CMHP PRIVATE LIMITED"))

        self.assertEqual(result["kind"], "Purchase")
        self.assertEqual((result["number"], result["date"]), ("T1173", "2026-07-30"))
        self.assertEqual(result["party"], "NENSHI HEALTHCARE")
        self.assertEqual(result["gstin"], "24AKRPB8804E1ZA")
        self.assertEqual(result["tax"], "Local")
        self.assertEqual(result["total"], "59897.00")
        self.assertEqual(result["round_off"], "0.2")
        self.assertEqual(len(result["items"]), 5)
        self.assertEqual(result["items"][0]["hsn"], "29212100")
        self.assertEqual(result["items"][0]["batch"], "28")
        self.assertEqual(result["items"][0]["expiry"], "2/31")
        self.assertEqual(result["items"][0]["gst"], "18")
        self.assertTrue(any("reverse charge" in warning.lower() for warning in result["warnings"]))

    def test_compact_ocr_party_header_and_signature_footer(self):
        text = """GSTINVOICE Original for Buyer
NENSHIHEALTHCARE GSTIN:24AKRPB8804E1ZA InvoiceNo ：T1173 Dt.30-07-2026
Name&AddressofBuyer(Billedto): Name&AddressofConsignee(Shippedto): PlaceofSupply:24-GUJARAT
Name :CMHPPRIVATELIMITED Name :CMHPPRIVATELIMITED L.R.No ：
GSTIN ：24AAICC9380N1Z2
For NENSHI HEALTHCARE   TSC 0.1 % 0.00
Net Amount 59897.00
"""
        result = parse(text, own_company_names=("CMHP", "CMHP PRIVATE LIMITED"))

        self.assertEqual(result["kind"], "Purchase")
        self.assertEqual(result["number"], "T1173")
        self.assertEqual(result["supplier"], "NENSHI HEALTHCARE")
        self.assertEqual(result["customer"], "CMHP PRIVATE LIMITED")
        self.assertEqual(result["party"], "NENSHI HEALTHCARE")


if __name__ == "__main__":
    unittest.main()
