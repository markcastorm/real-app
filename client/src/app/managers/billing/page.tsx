"use client";

import React, { useState } from "react";
import { useAuth } from "@/app/(auth)/authProvider";
import Header from "@/components/Header";
import Loading from "@/components/Loading";
import { 
  Download, 
  FileText, 
  Calendar,
  DollarSign,
  CheckCircle,
  XCircle,
  Eye
} from "lucide-react";

// Mock billing data based on the screenshot
const mockBillingData = [
  {
    id: "15537",
    invoice: "Invoice #15537 - Dec 2024",
    status: "Paid",
    billingDate: "Dec 1, 2024",
    amount: "$540",
    downloadUrl: "#"
  },
  {
    id: "15536",
    invoice: "Invoice #15536 - Nov 2024", 
    status: "Paid",
    billingDate: "Nov 1, 2024",
    amount: "$540",
    downloadUrl: "#"
  },
  {
    id: "15535",
    invoice: "Invoice #15535 - Oct 2024",
    status: "Paid", 
    billingDate: "Oct 1, 2024",
    amount: "$540",
    downloadUrl: "#"
  },
  {
    id: "15534",
    invoice: "Invoice #15534 - Sep 2024",
    status: "Paid",
    billingDate: "Sep 1, 2024", 
    amount: "$540",
    downloadUrl: "#"
  },
  {
    id: "15533",
    invoice: "Invoice #15533 - Aug 2024",
    status: "Paid",
    billingDate: "Aug 1, 2024",
    amount: "$540", 
    downloadUrl: "#"
  },
  {
    id: "15532",
    invoice: "Invoice #15532 - Jul 2024",
    status: "Paid",
    billingDate: "Jul 1, 2024",
    amount: "$540",
    downloadUrl: "#"
  }
];

const BillingHistoryPage = () => {
  const { user } = useAuth();
  const [isLoading, setIsLoading] = useState(false);

  const handleDownload = (invoiceId: string) => {
    // Implement download functionality
    console.log("Downloading invoice:", invoiceId);
  };

  const handleDownloadCSV = () => {
    // Implement CSV download
    console.log("Downloading CSV");
  };

  if (isLoading) return <Loading />;

  return (
    <div className="dashboard-container bg-gray-50 min-h-screen">
      {/* Property Header Section */}
      <div className="bg-white border-b border-gray-200 p-6 mb-6">
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-4">
            <img 
              src="/api/placeholder/120/80" 
              alt="Property" 
              className="w-20 h-16 rounded-lg object-cover"
            />
            <div>
              <h1 className="text-xl font-semibold text-gray-900">Sunset Private Villa in Kuta Bali</h1>
              <p className="text-gray-600 flex items-center gap-1 mt-1">
                <span>📍</span>
                Kuta Selatan, Bali, Indonesia
              </p>
            </div>
          </div>
          <div className="flex items-center gap-4">
            <div className="text-right">
              <div className="flex items-center gap-2">
                <span className="bg-green-100 text-green-800 px-2 py-1 rounded-lg text-sm font-medium">
                  Active Leases
                </span>
              </div>
              <div className="text-right mt-2">
                <div className="text-sm text-gray-600">Start Date</div>
                <div className="font-medium">08/09/2024</div>
              </div>
            </div>
            <div className="text-right">
              <div className="text-sm text-gray-600">End Date</div>
              <div className="font-medium">10/09/2024</div>
            </div>
            <div className="text-right">
              <div className="text-sm text-gray-600">Next Payment</div>
              <div className="font-medium">10/09/2024</div>
            </div>
            <div className="flex flex-col gap-2">
              <button className="flex items-center gap-2 px-4 py-2 border border-gray-300 rounded-lg hover:bg-gray-50 transition-colors">
                <Eye className="h-4 w-4" />
                Detail Property
              </button>
              <button className="flex items-center gap-2 px-4 py-2 bg-gray-900 text-white rounded-lg hover:bg-gray-800 transition-colors">
                <Download className="h-4 w-4" />
                Download Agreement
              </button>
            </div>
          </div>
        </div>
      </div>

      {/* Billing History Section */}
      <div className="bg-white rounded-lg shadow-sm border border-gray-200 mx-6">
        <div className="flex items-center justify-between p-6 border-b border-gray-200">
          <div>
            <h2 className="text-lg font-semibold text-gray-900">Billing History</h2>
            <p className="text-sm text-gray-600">Download your previous plan receipts and usage details.</p>
          </div>
          <button 
            onClick={handleDownloadCSV}
            className="flex items-center gap-2 px-4 py-2 border border-gray-300 rounded-lg hover:bg-gray-50 transition-colors"
          >
            <Download className="h-4 w-4" />
            Download CSV
          </button>
        </div>

        {/* Table Header */}
        <div className="grid grid-cols-5 gap-4 px-6 py-3 border-b border-gray-200 bg-gray-50 text-sm font-medium text-gray-700">
          <div className="flex items-center gap-2">
            <input type="checkbox" className="w-4 h-4 text-primary border-gray-300 rounded" />
            Invoice
          </div>
          <div>Status</div>
          <div>Billing Date</div>
          <div>Amount</div>
          <div>Action</div>
        </div>

        {/* Table Rows */}
        <div className="divide-y divide-gray-200">
          {mockBillingData.map((item) => (
            <div key={item.id} className="grid grid-cols-5 gap-4 px-6 py-4 hover:bg-gray-50 transition-colors">
              <div className="flex items-center gap-3">
                <input type="checkbox" className="w-4 h-4 text-primary border-gray-300 rounded" />
                <div className="flex items-center gap-2">
                  <FileText className="h-5 w-5 text-gray-400" />
                  <span className="text-sm text-gray-900">{item.invoice}</span>
                </div>
              </div>
              <div>
                <span className="inline-flex items-center gap-1 px-2 py-1 rounded-full text-xs font-medium bg-green-100 text-green-800">
                  <CheckCircle className="h-3 w-3" />
                  {item.status}
                </span>
              </div>
              <div className="text-sm text-gray-900">{item.billingDate}</div>
              <div className="text-sm font-medium text-gray-900">{item.amount}</div>
              <div>
                <button 
                  onClick={() => handleDownload(item.id)}
                  className="flex items-center gap-1 px-3 py-1 text-sm text-gray-600 border border-gray-300 rounded-lg hover:bg-gray-50 transition-colors"
                >
                  <Download className="h-3 w-3" />
                  Download
                </button>
              </div>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
};

export default BillingHistoryPage;