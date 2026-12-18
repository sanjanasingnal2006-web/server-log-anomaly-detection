// Reads the server log and counts stats for every minute.
// Python was slow for this so I wrote the parsing part in C++.
//
// compile: g++ -O2 -std=c++17 log_parser.cpp -o log_parser
// run:     ./log_parser data/access.log output/minute_stats.csv

#include <iostream>
#include <fstream>
#include <string>
#include <map>
#include <set>
#include <chrono>

using namespace std;

struct Stats {
    int requests = 0;
    int errors = 0;          // status 500
    double totalLatency = 0;
    set<string> ips;         // to count unique visitors
};

int main(int argc, char* argv[]) {
    if (argc < 3) {
        cout << "usage: ./log_parser <log file> <output csv>\n";
        return 1;
    }

    ifstream in(argv[1]);
    if (!in) {
        cout << "could not open " << argv[1] << "\n";
        return 1;
    }

    auto start = chrono::steady_clock::now();

    // key = "HH:MM", map keeps them sorted by time
    map<string, Stats> minutes;
    map<string, int> endpointErrors;

    string line;
    int good = 0, bad = 0;

    while (getline(in, line)) {
        // example: 192.168.1.10 [18/Dec/2026:10:00:01] "GET /api/products" 200 0.045
        int space = line.find(' ');
        int open = line.find('[');
        int quote1 = line.find('"');
        int quote2 = line.find('"', quote1 + 1);

        if (space == -1 || open == -1 || quote1 == -1 || quote2 == -1) {
            bad++;
            continue;
        }

        string ip = line.substr(0, space);
        string minute = line.substr(open + 13, 5);   // HH:MM

        string request = line.substr(quote1 + 1, quote2 - quote1 - 1);
        string path = request.substr(request.find(' ') + 1);

        string rest = line.substr(quote2 + 2);       // "200 0.045"
        int sp = rest.find(' ');
        if (sp == -1) {
            bad++;
            continue;
        }
        int status = stoi(rest.substr(0, sp));
        double latency = stod(rest.substr(sp + 1));

        Stats& s = minutes[minute];
        s.requests++;
        s.totalLatency += latency;
        s.ips.insert(ip);
        if (status >= 500) {
            s.errors++;
            endpointErrors[path]++;
        }
        good++;
    }

    ofstream out(argv[2]);
    out << "minute,requests,errors,error_rate,avg_latency,unique_ips\n";
    for (auto& p : minutes) {
        Stats& s = p.second;
        out << p.first << ","
            << s.requests << ","
            << s.errors << ","
            << (double)s.errors / s.requests << ","
            << s.totalLatency / s.requests << ","
            << s.ips.size() << "\n";
    }
    out.close();

    ofstream ep("output/endpoint_errors.csv");
    ep << "endpoint,errors\n";
    for (auto& p : endpointErrors) {
        ep << p.first << "," << p.second << "\n";
    }
    ep.close();

    auto end = chrono::steady_clock::now();
    double seconds = chrono::duration<double>(end - start).count();

    cout << "lines parsed:  " << good << "\n";
    cout << "broken lines:  " << bad << "\n";
    cout << "minutes:       " << minutes.size() << "\n";
    cout << "time taken:    " << seconds << " s\n";
    cout << "speed:         " << (int)((good + bad) / seconds) << " lines/sec\n";
    return 0;
}
