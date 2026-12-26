# Test results

Pytest exit status 0. Recorded totals: 167 passed, 0 failure, 0 error, 0 skipped.

V1–V4 columns show passed / failed / errors / skipped. Test durations are in seconds.

| Module | Requirement | V1 | V2 | V3 | V4 | Seconds |
| --- | --- | --- | --- | --- | --- | --- |
| aes | C2 | 7/0/0/0 | 1/0/0/0 | 1/0/0/0 | 8/0/0/0 | 0.57 |
| cli | Final file tool | 0/0/0/0 | 0/0/0/0 | 7/0/0/0 | 5/0/0/0 | 51.70 |
| compliance | Course rules | 0/0/0/0 | 0/0/0/0 | 0/0/0/0 | 0/0/0/0 | 0.05 |
| gf256 | C2 | 4/0/0/0 | 1/0/0/0 | 1/0/0/0 | 3/0/0/0 | 0.03 |
| mac | C4 | 6/0/0/0 | 1/0/0/0 | 1/0/0/0 | 5/0/0/0 | 2.35 |
| modes | C3 | 3/0/0/0 | 1/0/0/0 | 1/0/0/0 | 7/0/0/0 | 22.87 |
| numtheory | C1 | 4/0/0/0 | 4/0/0/0 | 9/0/0/0 | 38/0/0/0 | 104.36 |
| rsa | C5 | 8/0/0/0 | 1/0/0/0 | 2/0/0/0 | 2/0/0/0 | 8.48 |
| sha256 | C4 | 5/0/0/0 | 1/0/0/0 | 1/0/0/0 | 12/0/0/0 | 5.28 |
| vectors | Vector metadata | 0/0/0/0 | 0/0/0/0 | 0/0/0/0 | 0/0/0/0 | 0.01 |

## Vector results

| Module | Vector | Source | Result |
| --- | --- | --- | --- |
| aes | aes128-ecb-gfsbox-0 | NIST CAVS 11.1 AESVS ECB GFSbox AES-128 [ENCRYPT] COUNT 0 | passed |
| aes | fips197-app-b | FIPS 197 (2001), Appendix B | passed |
| aes | fips197-app-c1 | FIPS 197 (2001), Appendix C.1 | passed |
| aes | sp800-38a-f1-1 | NIST SP 800-38A, F.1.1, first block | passed |
| aes_internal | key-schedule | FIPS 197 (2001), Appendix A.1 | passed |
| aes_internal | sbox | FIPS 197 (2001), Figure 7 | passed |
| aes_internal | initial-add-round-key | FIPS 197 (2001), Appendix B, initial AddRoundKey | passed |
| gf256 | multiply-57-83 | FIPS 197 (2001), Section 4.2 | passed |
| gf256 | multiply-57-13 | FIPS 197 (2001), Section 4.2 | passed |
| gf256 | xtime-chain | FIPS 197 (2001), Section 4.2 | passed |
| gf256 | inverse-53 | GitHub issue #11, AES finite-field inverse example | passed |
| mac | rfc4231-case-1 | RFC 4231 Section 4.2, Test Case 1 | passed |
| mac | rfc4231-case-2 | RFC 4231 Section 4.3, Test Case 2 | passed |
| mac | rfc4231-case-3 | RFC 4231 Section 4.4, Test Case 3 | passed |
| mac | rfc4231-case-4 | RFC 4231 Section 4.5, Test Case 4 | passed |
| mac | rfc4231-case-6 | RFC 4231 Section 4.7, Test Case 6 | passed |
| mac | rfc4231-case-7 | RFC 4231 Section 4.8, Test Case 7 | passed |
| modes | aes128-cbc-gfsbox-0 | NIST CAVS 11.1 AESVS CBC GFSbox AES-128 [ENCRYPT] COUNT 0 | passed |
| modes | sp800-38a-cbc | NIST SP 800-38A Section F.2.1 | passed |
| modes | sp800-38a-ctr | NIST SP 800-38A Section F.5.1 | passed |
| numtheory | egcd | GitHub issue #5, extended Euclid acceptance example | passed |
| numtheory | modinv | GitHub issue #5, modular inverse acceptance example | passed |
| numtheory | modexp | GitHub issue #6, modular exponentiation acceptance example | passed |
| numtheory | crt | GitHub issue #9, classic CRT acceptance example | passed |
| rsa | wycheproof-tc1 | C2SP Wycheproof rsa_signature_2048_sha256_test.json, tcId 1 | passed |
| rsa | wycheproof-tc2 | C2SP Wycheproof rsa_signature_2048_sha256_test.json, tcId 2 | passed |
| rsa | wycheproof-tc9 | C2SP Wycheproof rsa_signature_2048_sha256_test.json, tcId 9 | passed |
| rsa | wycheproof-tc10 | C2SP Wycheproof rsa_signature_2048_sha256_test.json, tcId 10 | passed |
| rsa | wycheproof-tc11 | C2SP Wycheproof rsa_signature_2048_sha256_test.json, tcId 11 | passed |
| rsa | wycheproof-tc12 | C2SP Wycheproof rsa_signature_2048_sha256_test.json, tcId 12 | passed |
| rsa | wycheproof-tc13 | C2SP Wycheproof rsa_signature_2048_sha256_test.json, tcId 13 | passed |
| rsa | wycheproof-tc14 | C2SP Wycheproof rsa_signature_2048_sha256_test.json, tcId 14 | passed |
| sha256 | sha256-shortmsg-8 | NIST CAVS 11.0 SHA256ShortMsg Len = 8 | passed |
| sha256 | empty | NIST CSRC SHA-256 examples / RFC 6234 Section 8.4 | passed |
| sha256 | abc | NIST CSRC SHA-256 examples / RFC 6234 Section 8.4 | passed |
| sha256 | 448-bit | NIST CSRC SHA-256 examples / RFC 6234 Section 8.4 | passed |
| sha256 | million-a | NIST CSRC SHA-256 examples / RFC 6234 Section 8.4 | passed |

## Individual results

| Module | Test | Result | Seconds |
| --- | --- | --- | --- |
| aes | test_v1_block_cipher[aes128-ecb-gfsbox-0] | passed | 0.001 |
| aes | test_v1_block_cipher[fips197-app-b] | passed | 0.001 |
| aes | test_v1_block_cipher[fips197-app-c1] | passed | 0.001 |
| aes | test_v1_block_cipher[sp800-38a-f1-1] | passed | 0.001 |
| aes | test_v1_key_schedule | passed | 0.000 |
| aes | test_v1_sbox | passed | 0.000 |
| aes | test_v1_initial_add_round_key | passed | 0.000 |
| aes | test_v2_reference_cipher | passed | 0.260 |
| aes | test_v3_round_trips | passed | 0.263 |
| aes | test_v4_invalid_lengths[0] | passed | 0.001 |
| aes | test_v4_invalid_lengths[15] | passed | 0.001 |
| aes | test_v4_invalid_lengths[17] | passed | 0.000 |
| aes | test_v4_uniform_bytes[0-0] | passed | 0.001 |
| aes | test_v4_uniform_bytes[0-255] | passed | 0.001 |
| aes | test_v4_uniform_bytes[255-0] | passed | 0.001 |
| aes | test_v4_uniform_bytes[255-255] | passed | 0.001 |
| aes | test_v4_one_bit_changes | passed | 0.036 |
| cli | test_v3_cli_round_trip[0] | passed | 1.646 |
| cli | test_v3_cli_round_trip[1] | passed | 0.323 |
| cli | test_v3_cli_round_trip[15] | passed | 0.275 |
| cli | test_v3_cli_round_trip[16] | passed | 0.235 |
| cli | test_v3_cli_round_trip[17] | passed | 0.226 |
| cli | test_v3_cli_round_trip[102400] | passed | 3.437 |
| cli | test_v3_cli_round_trip[1048576] | passed | 44.136 |
| cli | test_v4_detect_tampering[] | passed | 0.172 |
| cli | test_v4_detect_tampering[.enc] | passed | 0.250 |
| cli | test_v4_detect_tampering[.hmac] | passed | 0.242 |
| cli | test_v4_detect_tampering[.sig] | passed | 0.252 |
| cli | test_v4_filesystem_and_key_errors | passed | 0.510 |
| compliance | test_library_compliance | passed | 0.042 |
| compliance | test_compliance_rejects_forbidden_source[import hashlib as hash_module-forbidden import hashlib] | passed | 0.001 |
| compliance | test_compliance_rejects_forbidden_source[from Crypto.Cipher import AES-forbidden import Crypto.Cipher] | passed | 0.000 |
| compliance | test_compliance_rejects_forbidden_source[m.gcd(a, b)-forbidden .gcd attribute] | passed | 0.000 |
| compliance | test_compliance_rejects_forbidden_source[pow(a, b, m)-forbidden modular pow()] | passed | 0.000 |
| compliance | test_compliance_rejects_forbidden_source[pow(a, b, mod=m)-forbidden modular pow()] | passed | 0.001 |
| compliance | test_compliance_rejects_forbidden_source[pow(a, exp=-1)-forbidden negative exponent in pow()] | passed | 0.000 |
| compliance | test_compliance_rejects_forbidden_source[source6-256-entry integer table] | passed | 0.001 |
| gf256 | test_v1_field_examples[multiply-57-83] | passed | 0.000 |
| gf256 | test_v1_field_examples[multiply-57-13] | passed | 0.000 |
| gf256 | test_v1_field_examples[xtime-chain] | passed | 0.000 |
| gf256 | test_v1_field_examples[inverse-53] | passed | 0.000 |
| gf256 | test_v2_field_properties | passed | 0.017 |
| gf256 | test_v3_field_inverses | passed | 0.012 |
| gf256 | test_v4_field_validation[-1] | passed | 0.000 |
| gf256 | test_v4_field_validation[256] | passed | 0.000 |
| gf256 | test_v4_field_validation[1.5] | passed | 0.000 |
| mac | test_v1_rfc4231[rfc4231-case-1] | passed | 0.001 |
| mac | test_v1_rfc4231[rfc4231-case-2] | passed | 0.001 |
| mac | test_v1_rfc4231[rfc4231-case-3] | passed | 0.001 |
| mac | test_v1_rfc4231[rfc4231-case-4] | passed | 0.001 |
| mac | test_v1_rfc4231[rfc4231-case-6] | passed | 0.002 |
| mac | test_v1_rfc4231[rfc4231-case-7] | passed | 0.002 |
| mac | test_v2_hmac_reference | passed | 2.335 |
| mac | test_v3_tag_comparison | passed | 0.001 |
| mac | test_v4_empty_message[0] | passed | 0.001 |
| mac | test_v4_empty_message[63] | passed | 0.001 |
| mac | test_v4_empty_message[64] | passed | 0.001 |
| mac | test_v4_empty_message[65] | passed | 0.001 |
| mac | test_v4_empty_message[131] | passed | 0.001 |
| modes | test_v1_modes[aes128-cbc-gfsbox-0] | passed | 0.001 |
| modes | test_v1_modes[sp800-38a-cbc] | passed | 0.001 |
| modes | test_v1_modes[sp800-38a-ctr] | passed | 0.001 |
| modes | test_v2_modes_reference | passed | 9.577 |
| modes | test_v3_round_trips | passed | 13.261 |
| modes | test_v4_invalid_padding[] | passed | 0.000 |
| modes | test_v4_invalid_padding[\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00] | passed | 0.000 |
| modes | test_v4_invalid_padding[\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00] | passed | 0.000 |
| modes | test_v4_invalid_padding[xxxxxxxxxxxxxxx\x11] | passed | 0.000 |
| modes | test_v4_invalid_padding[\x01\x01\x01\x01\x01\x01\x01\x01\x01\x01\x01\x01\x01\x01\x02\x03] | passed | 0.000 |
| modes | test_v4_counter_wrap_and_lengths | passed | 0.032 |
| modes | test_v4_cbc_validation | passed | 0.001 |
| numtheory | test_v1_classic_examples[egcd] | passed | 0.001 |
| numtheory | test_v1_classic_examples[modinv] | passed | 0.000 |
| numtheory | test_v1_classic_examples[modexp] | passed | 0.000 |
| numtheory | test_v1_classic_examples[crt] | passed | 0.000 |
| numtheory | test_v2_egcd_and_inverse | passed | 0.104 |
| numtheory | test_v2_modexp | passed | 87.765 |
| numtheory | test_v2_primality | passed | 0.438 |
| numtheory | test_v2_primality_against_trial_division | passed | 0.032 |
| numtheory | test_v3_crt_round_trips | passed | 0.005 |
| numtheory | test_v3_generated_primes | passed | 0.489 |
| numtheory | test_v3_generated_prime_sizes[2] | passed | 0.000 |
| numtheory | test_v3_generated_prime_sizes[8] | passed | 0.001 |
| numtheory | test_v3_generated_prime_sizes[16] | passed | 0.001 |
| numtheory | test_v3_generated_prime_sizes[64] | passed | 0.003 |
| numtheory | test_v3_generated_prime_sizes[256] | passed | 0.015 |
| numtheory | test_v3_generated_prime_sizes[1024] | passed | 1.049 |
| numtheory | test_v3_generate_2048_bit_prime | passed | 14.384 |
| numtheory | test_v4_signed_egcd[0-0] | passed | 0.000 |
| numtheory | test_v4_signed_egcd[0--9] | passed | 0.000 |
| numtheory | test_v4_signed_egcd[-7-0] | passed | 0.000 |
| numtheory | test_v4_signed_egcd[-240--46] | passed | 0.000 |
| numtheory | test_v4_signed_egcd[240--46] | passed | 0.001 |
| numtheory | test_v4_invalid_inverse[2-4] | passed | 0.000 |
| numtheory | test_v4_invalid_inverse[3-1] | passed | 0.001 |
| numtheory | test_v4_invalid_inverse[3-0] | passed | 0.000 |
| numtheory | test_v4_invalid_inverse[3--7] | passed | 0.001 |
| numtheory | test_v4_modexp_edges | passed | 0.000 |
| numtheory | test_v4_composites_and_nonprimes[0] | passed | 0.000 |
| numtheory | test_v4_composites_and_nonprimes[1] | passed | 0.000 |
| numtheory | test_v4_composites_and_nonprimes[-7] | passed | 0.000 |
| numtheory | test_v4_composites_and_nonprimes[561] | passed | 0.000 |
| numtheory | test_v4_composites_and_nonprimes[1105] | passed | 0.000 |
| numtheory | test_v4_composites_and_nonprimes[1729] | passed | 0.000 |
| numtheory | test_v4_composites_and_nonprimes[2465] | passed | 0.000 |
| numtheory | test_v4_composites_and_nonprimes[2821] | passed | 0.001 |
| numtheory | test_v4_composites_and_nonprimes[6601] | passed | 0.000 |
| numtheory | test_v4_composites_and_nonprimes[8911] | passed | 0.000 |
| numtheory | test_v4_composites_and_nonprimes[2047] | passed | 0.001 |
| numtheory | test_v4_composites_and_nonprimes[3277] | passed | 0.000 |
| numtheory | test_v4_composites_and_nonprimes[4033] | passed | 0.000 |
| numtheory | test_v4_composites_and_nonprimes[4681] | passed | 0.001 |
| numtheory | test_v4_composites_and_nonprimes[8321] | passed | 0.000 |
| numtheory | test_v4_known_primes[2] | passed | 0.000 |
| numtheory | test_v4_known_primes[3] | passed | 0.000 |
| numtheory | test_v4_known_primes[97] | passed | 0.000 |
| numtheory | test_v4_known_primes[2305843009213693951] | passed | 0.002 |
| numtheory | test_v4_known_primes[170141183460469231731687303715884105727] | passed | 0.003 |
| numtheory | test_v4_known_primes[6864797660130609714981900799081393217269435300143305409394463459185543183397656052122559640661454554977296311391480858037121987999716643812574028291115057151] | passed | 0.057 |
| numtheory | test_v4_miller_rabin_rounds | passed | 0.000 |
| numtheory | test_v4_prime_generation_retries_with_fresh_bits | passed | 0.000 |
| numtheory | test_v4_invalid_crt[residues0-moduli0] | passed | 0.001 |
| numtheory | test_v4_invalid_crt[residues1-moduli1] | passed | 0.000 |
| numtheory | test_v4_invalid_crt[residues2-moduli2] | passed | 0.000 |
| numtheory | test_v4_invalid_crt[residues3-moduli3] | passed | 0.000 |
| numtheory | test_v4_crt_signed_residue_and_unit_modulus | passed | 0.000 |
| rsa | test_v1_wycheproof[wycheproof-tc1] | passed | 0.001 |
| rsa | test_v1_wycheproof[wycheproof-tc2] | passed | 0.001 |
| rsa | test_v1_wycheproof[wycheproof-tc9] | passed | 0.001 |
| rsa | test_v1_wycheproof[wycheproof-tc10] | passed | 0.001 |
| rsa | test_v1_wycheproof[wycheproof-tc11] | passed | 0.001 |
| rsa | test_v1_wycheproof[wycheproof-tc12] | passed | 0.001 |
| rsa | test_v1_wycheproof[wycheproof-tc13] | passed | 0.001 |
| rsa | test_v1_wycheproof[wycheproof-tc14] | passed | 0.001 |
| rsa | test_v2_signatures | passed | 3.924 |
| rsa | test_v3_encryption_round_trips | passed | 1.859 |
| rsa | test_v3_full_size_key | passed | 2.666 |
| rsa | test_v4_signature_edges | passed | 0.028 |
| rsa | test_v4_key_validation | passed | 0.000 |
| sha256 | test_v1_digest[sha256-shortmsg-8] | passed | 0.001 |
| sha256 | test_v1_digest[empty] | passed | 0.001 |
| sha256 | test_v1_digest[abc] | passed | 0.000 |
| sha256 | test_v1_digest[448-bit] | passed | 0.001 |
| sha256 | test_v1_digest[million-a] | passed | 2.555 |
| sha256 | test_v2_sha256_reference | passed | 2.707 |
| sha256 | test_v3_consistent_bytes_like_inputs | passed | 0.001 |
| sha256 | test_v4_padding_boundaries[0] | passed | 0.001 |
| sha256 | test_v4_padding_boundaries[1] | passed | 0.000 |
| sha256 | test_v4_padding_boundaries[55] | passed | 0.000 |
| sha256 | test_v4_padding_boundaries[56] | passed | 0.001 |
| sha256 | test_v4_padding_boundaries[57] | passed | 0.001 |
| sha256 | test_v4_padding_boundaries[63] | passed | 0.001 |
| sha256 | test_v4_padding_boundaries[64] | passed | 0.001 |
| sha256 | test_v4_padding_boundaries[65] | passed | 0.001 |
| sha256 | test_v4_padding_boundaries[119] | passed | 0.001 |
| sha256 | test_v4_padding_boundaries[120] | passed | 0.001 |
| sha256 | test_v4_padding_boundaries[128] | passed | 0.001 |
| sha256 | test_v4_invalid_input | passed | 0.000 |
| vectors | test_vector_catalog[numtheory] | passed | 0.001 |
| vectors | test_vector_catalog[gf256] | passed | 0.001 |
| vectors | test_vector_catalog[aes] | passed | 0.001 |
| vectors | test_vector_catalog[aes_internal] | passed | 0.000 |
| vectors | test_vector_catalog[modes] | passed | 0.001 |
| vectors | test_vector_catalog[sha256] | passed | 0.000 |
| vectors | test_vector_catalog[mac] | passed | 0.001 |
| vectors | test_vector_catalog[rsa] | passed | 0.001 |
| vectors | test_vector_requires_source | passed | 0.002 |
