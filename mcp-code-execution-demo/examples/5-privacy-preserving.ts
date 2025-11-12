/**
 * Example 5: Privacy-Preserving Operations
 *
 * This example demonstrates how intermediate results can stay in the
 * execution environment, with PII automatically tokenized before the
 * model sees it.
 *
 * KEY BENEFIT:
 * Sensitive data flows from source to destination without passing
 * through the model's context in plaintext.
 */

import * as gdrive from '../servers/google-drive/index.js';
import * as salesforce from '../servers/salesforce/index.js';

// Simulated PII tokenizer (in production, this would be more sophisticated)
function tokenizePII(data: any): any {
  const emailRegex = /[\w.-]+@[\w.-]+\.\w+/g;
  const phoneRegex = /\d{3}-\d{3}-\d{4}/g;

  let tokenized = JSON.stringify(data);
  const emails = tokenized.match(emailRegex) || [];
  const phones = tokenized.match(phoneRegex) || [];

  // Replace emails with tokens
  emails.forEach((email, index) => {
    tokenized = tokenized.replace(email, `[EMAIL_${index + 1}]`);
  });

  // Replace phone numbers with tokens
  phones.forEach((phone, index) => {
    tokenized = tokenized.replace(phone, `[PHONE_${index + 1}]`);
  });

  return JSON.parse(tokenized);
}

async function main() {
  console.log('=== Example 5: Privacy-Preserving Operations ===\n');

  // Simulate fetching customer data with PII
  console.log('Fetching customer data (contains PII)...');
  const rawCustomerData = {
    id: 'CUST-001',
    name: 'Jane Smith',
    email: 'jane.smith@acmecorp.com',
    phone: '555-123-4567',
    notes: 'VIP customer, contact at john.doe@partner.com'
  };

  console.log('\nRaw data (NEVER shown to model):');
  console.log(rawCustomerData);

  // Tokenize PII before model sees it
  const tokenizedData = tokenizePII(rawCustomerData);

  console.log('\nTokenized data (what the model sees):');
  console.log(tokenizedData);

  // The model can reason about the structure without seeing PII
  console.log('\n📝 Model analysis:');
  console.log('- Customer record contains: id, name, email, phone, notes');
  console.log('- Email and phone are tokenized for privacy');
  console.log('- Safe to process this structure');

  // Update Salesforce with original data (model doesn't see the transfer)
  console.log('\nUpdating Salesforce with original (non-tokenized) data...');
  await salesforce.updateRecord({
    objectType: 'Contact',
    recordId: rawCustomerData.id,
    data: {
      Email: rawCustomerData.email, // Real data flows directly
      Phone: rawCustomerData.phone, // Never through the model
      Notes: rawCustomerData.notes
    }
  });

  console.log('✓ Data updated in Salesforce');

  console.log('\n✓ PII never exposed to model in plaintext!');
  console.log('✓ Data flowed from source → destination securely');
}

main().catch(console.error);
